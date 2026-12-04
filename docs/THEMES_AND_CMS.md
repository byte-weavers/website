# Byte Weavers themes and CMS

The existing orange Classic theme remains the default, using the unchanged PHP source and legacy static build. Midnight (navy/teal, engineering-led) and Editorial (ivory/indigo, editorial grid and serif typography) have independent presentation styles and share content/site.json. The modern generator covers all seven primary routes and existing portfolio/article detail URLs. Original project/article text is retained in simplified detail layouts; case study outcomes are not invented.

## CMS
Open https://app.pagescms.org/ and select byte-weavers/website on main after merge. Install/authorize Pages CMS for the organization if necessary. Website settings > Published theme > Save triggers GitHub Pages deployment. New theme content is editable via New themes — website content. Classic retains its original PHP content by design; those fields do not alter the orange theme. Existing article bodies and project detail bodies are still maintained in the original PHP files. Image paths are repository-relative; upload to images.

## Testing
Run python3 scripts/test-themes.py from the root, or use BW_THEME=midnight bash scripts/build-static.sh (editorial or classic also valid). The validation workflow runs all three builds on pull requests. Browser, accessibility, visual review and live lead submission still need verification. The new form confirms success only on a JSON response with ok=true; if Apps Script CORS/network prevents confirmation, it shows an honest uncertain status and leaves inputs intact. No Apps Script production deployment or test lead has been sent. The existing orange contact form remains unchanged.

## Deployment
The existing main-branch Pages workflow publishes the CMS selection. The destructive old import workflow is retired on this branch. Legacy demo HTML files remain in source for Classic compatibility, but modern builds exclude them. Review the PR before merging; no production change until merge. Verify that existing portfolio/article details are visually appropriate and that the original logo remains legible on both designs.
