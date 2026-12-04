# J. Korin website revamp

A responsive static redesign of the J. Korin textile website. The build includes 25 public content pages, seven product detail pages within that total, and a legacy Vision & Mission redirect. The existing J. Korin site is the source for website copy, product information, photography, and gallery content.

## Preview the included build

Install Python 3.10 or newer. From the repository root:

```sh
python -m http.server 8216 --bind 127.0.0.1 --directory dist
```

Open [the local site](http://127.0.0.1:8216/). The site uses root-relative URLs, so run it through the local server. Serve the contents of `dist/` at the root of the target domain or configure a base path before deploying under a subdirectory.

## Project layout

| Path | Purpose |
| --- | --- |
| `routes.json` | Existing website routes and Gallery query variants used by the build |
| `fetch.py` | Downloads source pages into the ignored `.source/` cache |
| `build.py` | Renders the HTML and downloads referenced media |
| `dist/assets/site.css` | Base layout and components |
| `dist/assets/design.css` | Brand palette, page layouts, and responsive styling |
| `dist/assets/site.js` | Navigation, Gallery views, and inquiry draft behavior |
| `dist/` | Ready-to-serve build, tracked so the repository works without fetching the original site |
| `.openai/hosting.json` | Deployment configuration for the existing private Sites preview |

## Rebuild

Install Python and curl, then run:

```sh
python -m venv .venv
```

Activate the virtual environment with `.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` in Bash. Then run:

```sh
python -m pip install -r requirements.txt
python fetch.py
python build.py
```

The fetch and build commands use the public J. Korin website and require internet access. The fetch step reuses files in `.source/` where available. To refresh a specific page, remove only its cached numbered HTML file and rerun the fetch step. The tracked `dist/` remains sufficient for local preview if the source site is temporarily unavailable.

For a content or markup change, edit the generator and rerun the build. The CSS and JavaScript are maintained directly in `dist/assets/` and are reused by the generator. Review both the source change and generated output before committing.

## Upload to GitHub

Create an empty GitHub repository, then run the following from this directory, replacing the owner and repository name:

```sh
git remote add origin https://github.com/YOUR-ACCOUNT/YOUR-REPOSITORY.git
git push -u origin HEAD:main
```

The repository history contains the design and static assets. Keep the repository private if distribution of J. Korin source content and imagery has not been approved. A GitHub push stores the source. Hosting the website requires a separate deployment configuration.

## Form behavior

The inquiry form prepares an email draft. The current J. Korin form is also linked from the site. Career applications and resume uploads use the original J. Korin website. Connect and verify production form delivery before replacing the live site.
