# 50 Nigerian News Pages - Combined RSS

Includes 30 Nigerian news publisher homepages and 20 distinct Punch category pages. These are **50 pages, not 50 independent publishers**.

The initial `docs/feed.xml` contains 50 **source directory entries**, not fabricated news headlines. After deployment, the updater fetches genuine RSS/Atom articles where available, discovers feeds from other homepages, and replaces the directory entries with collected headlines. `status.json` shows per-source successes and failures after each update.

## Deploy
1. Create a public GitHub repository called `nigeria-50-news-rss`.
2. Upload the entire folder contents, preserving `.github/workflows/update.yml`.
3. In Settings > Pages choose **GitHub Actions** as the publishing source. The workflow deploys `docs/` itself.
4. In Settings > Actions > General, allow read/write workflow permissions. In Actions run **Update Nigerian News RSS** once. Enable workflows if prompted.
5. Subscribe to `https://YOUR-USERNAME.github.io/nigeria-50-news-rss/feed.xml` (replace YOUR-USERNAME).

The workflow is scheduled every 15 minutes; GitHub may delay or occasionally skip scheduled runs. Not all 50 publisher feeds are independently confirmed active. Sites can block requests, change feeds, or return no articles. The updater does not invent headlines; it retains previously fetched items and publishes up to 500 recent entries. It uses publisher titles and links, not full article copies.

The workflow deploys directly with `actions/deploy-pages`, because commits made with the built-in GitHub token do not automatically trigger a branch-based Pages rebuild.
