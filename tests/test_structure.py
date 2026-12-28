"""Structure checks for every plugin: manifests, frontmatter, links and listing budget.

Run with: python3 -m unittest discover -s tests
"""
import glob
import json
import os
import re
import unittest

from support import ROOT, tracked_files

try:
    import yaml
except ImportError as error:  # reported as skipped, never as passed
    raise unittest.SkipTest("PyYAML is required: python3 -m pip install pyyaml") from error

PLUGINS = os.path.join(ROOT, "plugins")
# Skill names plus descriptions that Claude Code lists to the model stay under this size for a project
# that installs every general plugin and up to three engine plugins.
LISTING_BUDGET = 8000
ENGINE_PLUGINS = tuple(f"ogs-{name}" for name in ("godot", "unity", "unreal", "web", "defold", "love", "bevy",
                                                  "pygame", "roblox", "ebitengine"))
DESCRIPTION_LIMIT = 120


def plugin_dirs():
    return sorted(os.path.join(PLUGINS, name) for name in os.listdir(PLUGINS)
                  if os.path.isdir(os.path.join(PLUGINS, name)))


def markdown_files():
    for folder, dirs, files in os.walk(PLUGINS):
        dirs[:] = sorted(d for d in dirs if d not in ("node_modules", ".godot"))
        for name in sorted(files):
            if name.endswith(".md"):
                yield os.path.join(folder, name)


def frontmatter(path):
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not match:
        return None, text
    return yaml.safe_load(match.group(1)), text[match.end():]


def skills():
    for plugin in plugin_dirs():
        base = os.path.join(plugin, "skills")
        for name in sorted(os.listdir(base)) if os.path.isdir(base) else []:
            yield os.path.basename(plugin), name, os.path.join(base, name, "SKILL.md")


def agents():
    for plugin in plugin_dirs():
        base = os.path.join(plugin, "agents")
        for name in sorted(os.listdir(base)) if os.path.isdir(base) else []:
            yield os.path.basename(plugin), name.removesuffix(".md"), os.path.join(base, name)


class Manifests(unittest.TestCase):
    def test_marketplace_lists_exactly_the_plugin_folders(self):
        with open(os.path.join(ROOT, ".claude-plugin", "marketplace.json"), encoding="utf-8") as handle:
            market = json.load(handle)
        listed = {entry["name"]: entry["source"] for entry in market["plugins"]}
        folders = {os.path.basename(path) for path in plugin_dirs()}
        self.assertEqual(set(listed), folders)
        for name, source in listed.items():
            self.assertEqual(source, f"./plugins/{name}")

    def test_each_plugin_has_manifest_and_readme(self):
        for plugin in plugin_dirs():
            with self.subTest(plugin=os.path.basename(plugin)):
                with open(os.path.join(plugin, ".claude-plugin", "plugin.json"), encoding="utf-8") as handle:
                    manifest = json.load(handle)
                self.assertEqual(manifest["name"], os.path.basename(plugin))
                self.assertFalse(manifest["name"].startswith(("claude-", "anthropic-")))
                self.assertEqual(manifest["license"], "MIT")
                with open(os.path.join(plugin, "README.md"), encoding="utf-8") as handle:
                    self.assertGreaterEqual(len(handle.read().split()), 40)


class Frontmatter(unittest.TestCase):
    def test_skills(self):
        for plugin, name, path in skills():
            with self.subTest(skill=f"{plugin}:{name}"):
                meta, body = frontmatter(path)
                self.assertIsNotNone(meta, "missing or broken frontmatter")
                self.assertEqual(meta.get("name"), name)
                self.assertTrue(meta.get("description"), "no description")
                self.assertLessEqual(len(meta["description"]), DESCRIPTION_LIMIT)
                self.assertTrue(body.strip())

    def test_agents(self):
        for plugin, name, path in agents():
            with self.subTest(agent=f"{plugin}:{name}"):
                meta, body = frontmatter(path)
                self.assertIsNotNone(meta, "missing or broken frontmatter")
                self.assertEqual(meta.get("name"), name)
                self.assertTrue(meta.get("description"))
                self.assertLessEqual(len(meta["description"]), DESCRIPTION_LIMIT)
                self.assertTrue(body.strip())

    def test_listing_budget(self):
        sizes = {}
        for plugin, name, path in skills():
            meta, _ = frontmatter(path)
            if meta and not meta.get("disable-model-invocation"):
                sizes[plugin] = sizes.get(plugin, 0) + len(f"{plugin}:{name}") + len(meta["description"])
        general = sum(size for plugin, size in sizes.items() if plugin not in ENGINE_PLUGINS)
        engines = sorted((sizes.get(plugin, 0) for plugin in ENGINE_PLUGINS), reverse=True)
        total = general + sum(engines[:3])
        self.assertLess(total, LISTING_BUDGET, f"general plugins and three engines use {total} characters")


class Content(unittest.TestCase):
    def test_relative_links_resolve(self):
        link = re.compile(r"\]\((?!https?:|#|mailto:)([^)\s]+?)(?:#[^)]*)?\)")
        for path in markdown_files():
            with open(path, encoding="utf-8") as handle:
                text = handle.read()
            for target in link.findall(text):
                with self.subTest(file=os.path.relpath(path, ROOT), link=target):
                    self.assertTrue(os.path.exists(os.path.join(os.path.dirname(path), target)))

    def test_skill_and_agent_references_exist(self):
        known = {f"{p}:{n}" for p, n, _ in skills()} | {f"{p}:{n}" for p, n, _ in agents()}
        reference = re.compile(r"\bogs-[a-z]+:[a-z0-9][a-z0-9-]*")
        folders = [ROOT] + [os.path.join(ROOT, name) for name in ("docs", "evals")]
        paths = list(markdown_files()) + [os.path.join(folder, name) for folder in folders
                                          for name in sorted(os.listdir(folder)) if name.endswith((".md", ".json"))]
        for path in paths:
            with open(path, encoding="utf-8") as handle:
                for target in reference.findall(handle.read()):
                    with self.subTest(file=os.path.relpath(path, ROOT), reference=target):
                        self.assertIn(target, known)

    def test_plugin_root_paths_exist(self):
        reference = re.compile(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+[\w/])")
        for plugin in plugin_dirs():
            for folder, _, files in os.walk(plugin):
                if "node_modules" in folder:
                    continue
                for name in files:
                    if not name.endswith((".md", ".json", ".sh")):
                        continue
                    path = os.path.join(folder, name)
                    with open(path, encoding="utf-8") as handle:
                        for target in reference.findall(handle.read()):
                            with self.subTest(file=os.path.relpath(path, ROOT), target=target):
                                self.assertTrue(os.path.exists(os.path.join(plugin, target.rstrip("/"))))

    def test_scripts_and_hooks_write_utf8(self):
        # Windows pipes use a legacy code page: a path or name outside it would end the script.
        for plugin in plugin_dirs():
            for kind in ("scripts", "hooks"):
                folder = os.path.join(plugin, kind)
                for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
                    if not name.endswith(".py"):
                        continue
                    with open(os.path.join(folder, name), encoding="utf-8") as handle:
                        text = handle.read()
                    if 'if __name__ == "__main__":' in text:
                        with self.subTest(script=os.path.relpath(os.path.join(folder, name), ROOT)):
                            self.assertIn('stream.reconfigure(encoding="utf-8"', text)

    def test_readme_counts_match_the_files(self):
        def count(pattern):
            return len(glob.glob(os.path.join(ROOT, "plugins", "*", pattern)))

        tools = count(os.path.join("scripts", "*.mjs"))
        for path in glob.glob(os.path.join(ROOT, "plugins", "*", "scripts", "*.py")):
            with open(path, encoding="utf-8") as handle:
                tools += "__main__" in handle.read()
        skills, agents = count(os.path.join("skills", "*", "SKILL.md")), count(os.path.join("agents", "*.md"))
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as handle:
            readme = handle.read()
        self.assertIn(f"{skills} skills · {agents} agents · {tools} command-line tools", readme)
        self.assertIn(f"{len(plugin_dirs())} plugins**", readme)
        with open(os.path.join(ROOT, ".claude-plugin", "marketplace.json"), encoding="utf-8") as handle:
            self.assertIn(f"{skills} skills, {agents} agents and {tools} tools", handle.read())

    def test_measuring_panels_are_identical_copies(self):
        # Every starter is copied alone into a project, so each needs its own file.
        for name in ("perf.js", "perf_overlay.gd"):
            copies = glob.glob(os.path.join(ROOT, "plugins", "*", "templates", "**", name), recursive=True)
            self.assertGreater(len(copies), 1, name)
            texts = set()
            for path in copies:
                with open(path, encoding="utf-8") as handle:
                    texts.add(handle.read())
            self.assertEqual(len(texts), 1, f"the copies of {name} differ")

    def test_flipbook_example_is_the_code_of_the_street(self):
        # The street runs in CI, so the example in the skill is known to work as long as they match.
        with open(os.path.join(ROOT, "plugins", "ogs-systems", "skills", "vfx", "references", "flipbooks.md"), encoding="utf-8") as handle:
            example = re.search(r"```gdscript\n(.*?)```", handle.read(), re.S).group(1)
        with open(os.path.join(ROOT, "plugins", "ogs-assets", "templates", "godot-street", "flipbook.gd"), encoding="utf-8") as handle:
            self.assertEqual(handle.read(), example)

    def test_former_name_is_gone(self):
        former = re.compile("c" + r"gs[-_:]|claude[ -]game[ -]" + "station", re.I)
        tracked = tracked_files()
        if not tracked:
            self.skipTest("not a Git checkout")
        for name in tracked:
            with self.subTest(file=name):
                self.assertIsNone(former.search(name))
                path = os.path.join(ROOT, name)
                if name == "CHANGELOG.md" or name.endswith((".lock", ".png")):
                    continue
                with open(path, encoding="utf-8", errors="replace") as handle:
                    self.assertIsNone(former.search(handle.read()))

    def test_no_placeholders(self):
        placeholder = re.compile(r"\b(TODO|FIXME|TBD|lorem ipsum)\b|<your[ _-]|add your (code|logic) here", re.I)
        for path in markdown_files():
            if os.sep + "templates" + os.sep in path:
                continue
            with open(path, encoding="utf-8") as handle:
                for number, line in enumerate(handle, 1):
                    with self.subTest(file=os.path.relpath(path, ROOT), line=number):
                        self.assertIsNone(placeholder.search(line), line.strip())


class Leftovers(unittest.TestCase):
    """Nothing that only a draft or the author's computer needed, and none of it in new projects."""

    FILES = re.compile(r"(^|/)(\.DS_Store|Thumbs\.db|desktop\.ini|__pycache__|node_modules|dist|target|\.godot|\.idea"
                       r"|\.vscode)(/|$)|\.(log|tmp|bak|orig|rej|swp|pyc|zip|import|uid)$|~$", re.I)

    def setUp(self):
        self.names = tracked_files()
        if not self.names:
            self.skipTest("not a Git checkout")

    def test_no_system_build_or_backup_files(self):
        self.assertEqual([name for name in self.names if self.FILES.search(name)], [])

    def test_no_spaces_at_the_end_of_lines(self):
        found = []
        for name in self.names:
            if name.endswith((".png", ".jpg")):
                continue
            with open(os.path.join(ROOT, name), encoding="utf-8") as handle:
                for number, line in enumerate(handle.read().split("\n"), 1):
                    # exactly two spaces after text are a line break in Markdown
                    is_break = name.endswith(".md") and re.search(r"\S  $", line)
                    if line != line.rstrip() and not is_break:
                        found.append(f"{name}:{number}")
        self.assertEqual(found, [])

    def test_every_starter_ignores_what_it_builds(self):
        for folder in sorted(glob.glob(os.path.join(PLUGINS, "*", "templates", "*", ""))):
            if folder.startswith(os.path.join(PLUGINS, "ogs-core", "")):
                continue  # init_project.py writes this file from its parts
            with self.subTest(template=os.path.relpath(folder, PLUGINS)):
                self.assertTrue(os.path.isfile(os.path.join(folder, ".gitignore")))


if __name__ == "__main__":
    unittest.main()
