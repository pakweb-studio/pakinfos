# Pak Infos — One-Time Setup Guide

This guide is written in plain words. You do these steps **only once**. After that you will publish and edit articles from your phone at `/admin`, and you will never need to edit code or upload a ZIP again.

Everything used here is **free**: GitHub, Cloudflare Pages and the Decap admin panel.

**You need:** an email address, a phone or computer, and about 30–40 minutes.

---

## Part 1 — Put the website files on GitHub (free)

1. Go to **github.com** and create a free account (or log in).
2. Click the **+** at the top right, then **New repository**.
3. Repository name: `pakinfos`. Choose **Public** (or Private, both work). Click **Create repository**.
4. On your computer, **unzip** the file `pakinfos-site.zip`. Open the unzipped folder. You will see folders such as `admin`, `content`, `functions`, `static`, `tools` and files such as `build.py` and `SETUP-GUIDE.md`.
5. On the new empty repository page, click **uploading an existing file**.
6. Select **everything inside** the unzipped folder (not the outer folder itself) and drag it into the GitHub page. Wait until all files finish uploading.
   - GitHub may show the folders as you upload them. That is normal.
   - If GitHub says there are too many files, upload the folders in two or three rounds.
7. Click **Commit changes** at the bottom.

You should now see the folders `admin`, `content`, `functions`, `static` and the files `build.py` and `SETUP-GUIDE.md` in your repository.

---

## Part 2 — Publish the website on Cloudflare Pages (free)

1. Go to **dash.cloudflare.com** and create a free account (or log in).
2. In the left menu click **Workers & Pages**, then **Create**, then the **Pages** tab, then **Connect to Git**.
3. Connect your GitHub account when asked, and select the `pakinfos` repository.
4. **Project name:** type `pakinfos`. Your free address will be `https://pakinfos.pages.dev`.
   - If Cloudflare says the name is already taken, choose a similar name (for example `pakinfos-pk`). Your address will then be `https://YOUR-NAME.pages.dev`. Use that address wherever this guide says `pakinfos.pages.dev`.
5. **Build settings:**
   - Framework preset: **None**
   - Build command: `python3 build.py`
   - Build output directory: `dist`
6. Click **Save and Deploy**. After one or two minutes your website is live.
7. Open `https://pakinfos.pages.dev` to see it.

If the build fails with a Python error, open your project on Cloudflare, go to **Settings > Variables and Secrets**, add a variable named `PYTHON_VERSION` with the value `3.11`, and click **Retry deployment**.

---

## Part 3 — Turn on the admin panel (GitHub login)

The admin panel is at `https://pakinfos.pages.dev/admin`. It uses your GitHub login, so only you can enter. There is no link to it anywhere on the public website.

### 3A. Create a GitHub login app

1. On GitHub click your profile picture, then **Settings**.
2. At the bottom of the left menu click **Developer settings**, then **OAuth Apps**, then **New OAuth App**.
3. Fill in:
   - **Application name:** Pak Infos Admin
   - **Homepage URL:** `https://pakinfos.pages.dev`
   - **Authorization callback URL:** `https://pakinfos.pages.dev/api/callback`
4. Click **Register application**.
5. Copy the **Client ID**.
6. Click **Generate a new client secret** and copy the secret immediately (GitHub shows it only once).

### 3B. Give the login app to Cloudflare

1. In Cloudflare open your `pakinfos` Pages project, then **Settings > Variables and Secrets**.
2. Add a variable named `GITHUB_CLIENT_ID` with the Client ID. Type: Plaintext.
3. Add a variable named `GITHUB_CLIENT_SECRET` with the secret. Type: **Secret**.
4. Save. Then go to **Deployments** and **Retry deployment** (or push any small change) so the variables are used.

### 3C. Tell the admin panel your GitHub repository name

1. On GitHub open your repository, then the folder `admin`, then the file `config.yml`.
2. Click the **pencil** (Edit) icon.
3. Find this line near the top:

   `repo: YOUR-GITHUB-USERNAME/pakinfos`

   Replace `YOUR-GITHUB-USERNAME` with your real GitHub username. Example: `repo: saeed123/pakinfos`
4. If your Cloudflare address is not `pakinfos.pages.dev`, also change the `base_url` line in the same way.
5. Click **Commit changes**. Wait two minutes for the website to update.

### 3D. First login

1. Open `https://pakinfos.pages.dev/admin`.
2. Click **Login with GitHub** and allow access.
3. You will see two sections: **Articles** and **Settings**.

If the login window does not open, allow pop-ups for the website in your browser and try again.

---

## Part 4 — How to publish a new article (every day use)

1. Open `/admin` and log in.
2. Click **Articles**, then **New Article**.
3. Fill the fields:
   - **Title:** include the exact phrase people search on Google.
   - **Category:** choose from the list.
   - **Date:** today's date.
   - **Cover image:** upload a wide picture (about 1200 x 630 pixels, under 200 KB). If you skip it, the default Pak Infos cover is used.
   - **Short description:** 1–2 sentences shown on article cards.
   - **SEO title** and **SEO meta description:** what Google shows in search results (about 60 and 155 characters).
   - **Most Searched:** switch on to show this article in the Most Searched section on the home page.
   - **Article body:** write in the editor.
4. Click **Publish** at the top, then **Publish now**.
5. In one to two minutes the article is live. The home page, category page, search and `sitemap.xml` update by themselves.

To **edit** an article: open **Articles**, click the article, change it and publish again.

### How to write the article body (follow this every time)

1. Start with the direct answer in the first 2–3 lines.
2. Use headings (Heading 2) for each part. The table of contents is made automatically from these headings.
3. Use numbered lists for steps.
4. Near the end add a heading **Frequently Asked Questions**. Write each question as a Heading 3 and the answer in plain text below it. (This also creates FAQ data for Google.)
5. Finish with a heading **Summary** and a short paragraph.
6. Write in your own words. Do not copy from other websites.
7. Where an amount or date can change, write: "please confirm from the official website".

---

## Part 5 — Settings you can change from the panel

Open **Settings > Site Settings and Home Page Texts** in the admin panel to change:

- Site name and tagline
- Site address (used in the sitemap and Google tags)
- Contact email (**empty by default — nothing is shown while it is empty**)
- Google AdSense publisher ID (empty until AdSense approves you)
- The texts on the home page

Click **Publish** and the changes go live in a minute or two.

---

## Part 6 — Connect your own domain (pakinfos.pk) later

1. In Cloudflare open your Pages project, then **Custom domains > Set up a domain** and enter `pakinfos.pk`. Follow the instructions. (Pakistani `.pk` domains are bought from a registrar; point its nameservers to Cloudflare if Cloudflare asks.)
2. When the domain works, change these **four** places once:
   1. Admin panel > Settings > **Site address** → `https://pakinfos.pk`
   2. GitHub > `admin/config.yml` → change `base_url`, `site_url` and `display_url` to `https://pakinfos.pk`
   3. GitHub > your OAuth App > change Homepage URL and Callback URL to `https://pakinfos.pk` and `https://pakinfos.pk/api/callback`
   4. Submit the new `https://pakinfos.pk/sitemap.xml` in Google Search Console.

---

## Part 7 — Google Search Console and AdSense (when ready)

**Google Search Console (free):** add your website, then submit `https://pakinfos.pages.dev/sitemap.xml`. This helps Google find new articles faster.

**Google AdSense:** apply when you have enough original articles and some visitors. All the pages Google requires (Privacy Policy, Terms, Disclaimer, Cookie Policy, DMCA, About and Contact) are already on the site. When AdSense approves you:

1. Copy your publisher ID (it looks like `pub-1234567890123456`).
2. Open admin > Settings > paste it into **Google AdSense publisher ID** and publish.
3. The website then adds the AdSense code to every page and creates the `ads.txt` file by itself.
4. If you serve visitors in Europe or the UK, turn on Google's free consent message in your AdSense account (Privacy & messaging).

---

## Safety and Privacy Notes

- The public website stores **no visitor data**: no login, no comments, no forms.
- The `/admin` page is not linked from any public page and is protected by your GitHub login. Do not share your GitHub password.
- Security headers are set in the `_headers` file (it is inside the `static` folder).
- Do not show your email or phone number on the website. Leave the Contact email setting empty unless you want to show it.
- The DMCA page explains that, while no email is shown, copyright owners can report through Cloudflare's abuse form or Google's removal tool. If you later add an email in Settings, it will appear on the Contact and DMCA pages automatically.

## If Something Goes Wrong

| Problem | What to do |
|---|---|
| Article does not appear after publishing | Wait 2–3 minutes. In Cloudflare open **Deployments** and check that the latest build says Success. |
| Build failed | Open the failed build log in Cloudflare. A common cause is a wrong category name or broken text in a file you edited by hand. |
| Cannot log in at /admin | Check the `repo:` line in `admin/config.yml`, the two variables in Cloudflare, and the Callback URL in the GitHub OAuth App. Allow pop-ups. |
| Changes do not show | Press refresh, or clear the browser cache. |

## What Is in This Folder

| Item | Purpose |
|---|---|
| `build.py` | Builds the website. Cloudflare runs it automatically. |
| `content/articles` | Your articles (the admin panel creates and edits these) |
| `content/pages` | About, Contact, Privacy Policy, Terms, Disclaimer, Cookie Policy and DMCA text |
| `content/settings/site.json` | Site settings (edited from the admin panel) |
| `content/uploads` | Images uploaded from the admin panel |
| `static` | Style, small scripts, favicon, security headers |
| `admin` | The admin panel (Decap CMS) |
| `functions/api` | Free Cloudflare login helper for the admin panel |
| `tools` | Helper scripts (not needed for daily use) |
