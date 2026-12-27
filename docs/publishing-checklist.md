# Before making the repository public

1. **Rename.** "Claude" is Anthropic's trademark. Pick a name of your own and say in the README that
   the project works with Claude Code. Plugin names must not start with `claude-` or `anthropic-`
   (the repository and marketplace names need the same care).
2. **Read every file once more** for personal data, internal addresses, tokens and material you
   may not redistribute. Check the whole Git history, not only the last commit:

   ```bash
   git log -p --all | grep -n -iE "password|secret|token|api[_-]?key|@.*\.(de|com)" | head -50
   ```

3. **Licence.** Keep `LICENSE` and `THIRD_PARTY_NOTICES.md` up to date. Replace the copyright
   holder if you publish under another name.
4. **Test on the three systems.** Let CI run on Ubuntu, Windows and macOS, and try the engines you care about by hand.
5. **Run the trigger evaluation** (`evals/`) and fix descriptions that attract the wrong requests.
6. **Try a clean install** on a machine without your settings:
   `/plugin marketplace add <owner>/<repo>`, then install each plugin.
7. **Plugin directory** (optional): each plugin needs a README, a licence and an icon; declare the
   hosts it contacts; follow Anthropic's submission rules.
8. **Versioning.** Raise `version` in each changed `plugin.json` and in the marketplace, and add
   a changelog entry.
