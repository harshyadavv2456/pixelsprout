# Private data feed: Search Console + Analytics + Bing into one private Google Sheet

Why this way: the repo and the site are public, so numbers must not be written here, and GitHub Actions logs and
artifacts of a public repo can be read by others. A private Sheet keeps the data in Google, needs no key file, and
Claude's daily run reads it through the Google Drive connector. Do it once, about 20 minutes, with the Google account that
owns Search Console and Analytics for playpixelsprout.com.

1. **Sheet.** Open sheets.new and name it `Pixelsprout SEO data`. Keep it Restricted. If this is not the Google account
   connected to Claude, share it with that account as Viewer.
2. **Google Cloud project.** At console.cloud.google.com create a project called `pixelsprout-seo`. Under APIs & Services >
   Library, enable **Google Search Console API** and **Google Analytics Data API**. Copy the project *number* from the dashboard.
3. **Consent screen.** APIs & Services > OAuth consent screen: app name `pixelsprout-seo`, your email, audience External.
   Then press **Publish app** (left in Testing, Google ends the permission after 7 days). It does not need verification for your own use.
4. **Script.** In the Sheet: Extensions > Apps Script. Paste `Code.gs` over the default code. In Project Settings tick
   "Show appsscript.json", then paste `appsscript.json` over that file. In Project Settings > Google Cloud Platform project,
   press Change project and enter the project number.
5. **Script Properties** (Project Settings, bottom):
   - `GSC_SITE`: `sc-domain:playpixelsprout.com` for a Domain property, or `https://www.playpixelsprout.com/` for a URL-prefix one.
   - `GA4_PROPERTY_ID`: the number in Analytics > Admin > Property details.
   - `BING_API_KEY` (optional): Bing Webmaster Tools > Settings > API access. Paste it here only, never in a chat or the repo.
6. **Run it.** In the editor choose the function `setup` and press Run, then allow access (Google warns that the app is
   unverified because it is your own: Advanced > continue). The `status` tab should say `ok`.

To stop it: Apps Script > Triggers > delete, or remove access at myaccount.google.com/permissions.
Not tested against the live accounts yet, because that needs the owner's sign-in.
