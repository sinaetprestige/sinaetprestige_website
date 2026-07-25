# Fix Git Remote Connection - Sina & Prestige Website

## Current Status
- **Old Repository:** https://github.com/sophiealfred9-a11y/sina-prestige
- **New Repository:** https://github.com/sinaetprestige/sinaetprestige_website
- **Local Git Status:** ✅ Already correctly pointing to new repo
- **GitHub Actions:** ✅ Workflow configured and FTP secrets added
- **OVH Status:** ⏳ Needs configuration update to use new repo

---

## Step 1: Verify Local Git Configuration (Optional)

Run this command in your terminal to confirm your local git is correct:

```powershell
git remote -v
```

**Expected output:**
```
origin	https://github.com/sinaetprestige/sinaetprestige_website.git (fetch)
origin	https://github.com/sinaetprestige/sinaetprestige_website.git (push)
```

✅ If you see this, your local git is already correct. Skip to Step 2.

---

## Step 2: Update OVH Deployment Settings

This is the important part! OVH is still pulling from the old repository.

### 2.1: Log in to OVH Control Panel
1. Go to https://www.ovh.com/manager/
2. Log in with your OVH credentials
3. Navigate to your hosting account

### 2.2: Find Git/Deployment Settings
1. Look for **Hosting** or **Web Hosting** section
2. Select your domain/hosting plan
3. Look for **Git** or **Deployment** settings
   - It might be under "Git modules", "Repository", or "Source Control"
   - It may also be in "Multisite" or "Advanced" settings

### 2.3: Update the Repository URL
1. Find the current repository URL field (should show: `https://github.com/sophiealfred9-a11y/sina-prestige`)
2. **Change it to:** `https://github.com/sinaetprestige/sinaetprestige_website.git`
3. Save/Update the settings

### 2.4: Update Branch (if needed)
- Make sure the branch is set to `main` or your default branch
- Save the changes

---

## Step 3: Verify the Update

### 3.1: Check OVH Settings
- Go back to OVH hosting panel
- Confirm the repository URL now shows: `https://github.com/sinaetprestige/sinaetprestige_website.git`

### 3.2: Trigger a Deployment (Optional)
1. In OVH panel, look for a "Deploy" or "Sync" button
2. Click it to pull the latest code from the new repository
3. Wait for the deployment to complete

---

## Step 4: Test the Connection

### 4.1: Local Test
```powershell
git fetch origin
git status
```

Both should show no errors.

### 4.2: Website Test
1. Visit your website (https://sinaetprestige.com or your domain)
2. Check that it's loading correctly with the latest changes
3. If changes don't appear, wait a few minutes for OVH to fully sync

---

## Troubleshooting

### Issue: OVH still won't deploy
- **Solution:** Clear OVH cache if available, or wait 15-30 minutes for settings to propagate
- Try triggering deployment again from OVH panel

### Issue: Git SSH vs HTTPS
- Make sure OVH is using **HTTPS URL**, not SSH
- Use: `https://github.com/sinaetprestige/sinaetprestige_website.git`
- Not: `git@github.com:sinaetprestige/sinaetprestige_website.git`

### Issue: Authentication errors
- Your GitHub account may need access to the new repository
- Make sure you have permission to access `sinaetprestige/sinaetprestige_website`
- If needed, contact the repo owner to add you as a collaborator

---

## Quick Reference

| Item | Value |
|------|-------|
| Local Git Remote | ✅ Already correct |
| New Repo URL | https://github.com/sinaetprestige/sinaetprestige_website.git |
| Branch | main |
| What to update | OVH deployment settings only |

---

## Quick Summary
- GitHub Actions is already set up and will auto-deploy to OVH via FTP
- Once OVH is configured to use the new repository, deployments will happen automatically
- Every push to `main` branch triggers the deployment workflow
- This configuration should take 5-10 minutes to complete
- After updating OVH settings, wait a few minutes for changes to take effect
- Test your website to verify the latest code is deployed
- Check the Troubleshooting section if you encounter any issues
