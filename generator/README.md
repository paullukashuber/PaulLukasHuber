# Picture generator

Draws all pictures in `../assets`, each in a light and a dark version. The text of the profile itself is in the main `README.md` and is edited there by hand. The snake comes from the Generate Snake workflow.

Needs Python 3.12 or newer. Run from the root of the repo:

```powershell
python -m pip install -r generator/requirements.txt
python generator/build.py
```

## What to change

- **Project names, years and tools:** the lists at the top of `build.py`. Projects also need text and links in the main `README.md`. The five names in the welcome picture are in `hero`.
- **A new project picture:** add a screenshot to `shots/`, then an entry in `art` near the end of `build.py`.
- **A screenshot:** replace the PNG in `shots/` with one of the same proportions.
- **Languages:** `languages.json` holds the bytes per language across the public repos. To refresh it:

```powershell
gh api graphql -f query='{user(login:"paullukashuber"){repositories(first:100,privacy:PUBLIC,isFork:false,ownerAffiliations:OWNER){nodes{name languages(first:20){edges{size node{name}}}}}}}' --jq '[.data.user.repositories.nodes[] | select(.name != "PaulLukasHuber") | .languages.edges[]] | group_by(.node.name) | map({(.[0].node.name): (map(.size) | add)}) | add' | Out-File -Encoding utf8NoBOM generator/languages.json
```

The font is Instrument Sans, licence in `font/OFL.txt`.
