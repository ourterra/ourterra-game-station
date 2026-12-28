# Before a new version

1. **Read every change**, above all in `plugins/*/hooks`, `plugins/*/scripts`, `.github/workflows` and
   the skills: this code and these instructions run on other people's computers.
2. **No personal data, internal addresses or tokens.** Check the whole Git history, not only the last
   commit:

   ```bash
   git log -p --all | grep -n -iE "password|secret|token|api[_-]?key|@.*\.(de|com)" | head -50
   ```

3. **Licences.** Keep `LICENSE` and `THIRD_PARTY_NOTICES.md` up to date.
4. **Tests on three systems.** CI must be green on the pull request. Then start the workflow "Engines
   on Windows and macOS": it also runs the automated tests on macOS. A job that ends with "not acquired
   by Runner" found no free machine at GitHub: start it again, this is not a failed test.
5. **Trigger evaluation** (`evals/`): run it when skill descriptions have changed.
6. **Versions.** Raise `version` in each changed `plugin.json` and in the marketplace, and add a
   changelog entry. Installed copies update only when the version changes.
7. **Clean install** in an empty profile, with the commands from the README.
8. **Names.** Third-party names, such as Claude, stay out of the project and plugin names.
