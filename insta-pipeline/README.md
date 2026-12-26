# Insta pipeline

## Stage 1: pipeline (no Instagram needed)
1. Create a public GitHub repo and upload everything here, including the `.github` folder.
2. Add a post: `posts/brand/001.jpg` + `posts/brand/001.txt` (caption). Same for `posts/openguide/`.
3. Actions tab > post > Run workflow. The log should say `TEST OK`.

## Stage 2: connection
1. Settings > Pages > deploy from branch `main`, folder `/ (root)`.
2. Switch both Instagram accounts to Creator or Business.
3. Create a Meta app at developers.facebook.com, add Instagram (login with Instagram), add both accounts, generate a token for each.

## Stage 3: go live
1. Settings > Secrets and variables > Actions. Secrets: `TOKEN_BRAND`, `TOKEN_OPENGUIDE`.
2. Same page, Variables: `LIVE` = `1`.
3. Run the workflow once by hand and check both accounts. After that it runs daily.

Tokens expire after 60 days. Refresh them monthly and update the secrets.
Name files 001, 002, 003: the lowest posts first. Use lowercase `.jpg`.
