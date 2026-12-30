# Archived workflows (not active)
GitHub runs only files in `.github/workflows/`. These were one-time imports or builds whose work is done (last runs late November to 6 December 2026). They are kept so they can be used again.
To bring one back: `git mv .github/workflow-archive/<name>.yml .github/workflows/` and push to main.
- `import.yml`: first-run Sefaria import by scope (replaced by `import_all.yml`).
- `import_more_a.yml`: Yerushalmi + Tosefta. `import_targum_a.yml`: Targumim. `import_thought_a.yml`: Musar, Chasidut, Kabbalah, Thought.
- `targum_versions.yml`: all legal Targum versions. `ai_links.yml`: suggested links by a model (AI; the site has no other need for it).
