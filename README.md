# J. Korin

A static website with 25 responsive content pages. Edit the HTML files directly. Shared CSS, browser JavaScript, fonts, and images are in `assets/`. The JavaScript powers the mobile menu, gallery, and inquiry email draft.

## Deploy

On GitHub, open **Settings → Pages**. Select **Deploy from a branch**, then choose **main** and **/(root)**. GitHub displays the published URL when deployment is ready.

For another static host, publish the repository root with an empty build command. The entry point is `index.html`. Links are relative so the same files work at a domain root or a project subpath.

## Page links

Each page has its own URL after deployment. For example:

- Home — `/`
- Our Profile — `/pages/our-profile/`
- Our History — `/pages/our-history/`
- Vision & Mission — `/pages/vision-mission/`
- Our Team — `/pages/our-team/`
- Products — `/products/`
- Gallery — `/gallery/`
- Contact — `/contact-us/`

These paths are relative to your published site root.

## Local preview

Serve the project folder with a static server such as VS Code Live Server. There is no install or build step.

## Forms

Send Inquiry prepares an email draft. Career applications and resume uploads link to the existing J. Korin forms.
