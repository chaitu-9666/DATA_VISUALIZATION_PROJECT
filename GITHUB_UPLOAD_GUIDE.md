# GitHub Upload Guide - Step by Step Instructions

## Prerequisites

### Step 1: Install Git (if not already installed)

1. **Download Git:**
   - Go to: https://git-scm.com/download/win
   - Download the Windows installer
   - Run the installer with default settings

2. **Verify Installation:**
   - Open PowerShell or Command Prompt
   - Run: `git --version`
   - You should see the Git version number

### Step 2: Create a GitHub Account (if you don't have one)

1. Go to: https://github.com
2. Click "Sign up"
3. Follow the registration process

---

## Uploading Your Project to GitHub

### Step 3: Create a New Repository on GitHub

1. **Login to GitHub:**
   - Go to https://github.com and sign in

2. **Create New Repository:**
   - Click the "+" icon in the top right corner
   - Select "New repository"

3. **Repository Settings:**
   - **Repository name:** `data-visualization-dashboard` (or any name you prefer)
   - **Description:** "Dynamic Data Visualization Dashboard - Upload and visualize data from Excel/CSV files"
   - **Visibility:** Choose "Public" or "Private"
   - **DO NOT** check "Initialize this repository with a README" (we already have files)
   - Click "Create repository"

4. **Copy the Repository URL:**
   - After creating, GitHub will show you a URL like:
   - `https://github.com/your-username/data-visualization-dashboard.git`
   - Copy this URL (you'll need it later)

---

### Step 4: Initialize Git in Your Project

1. **Open PowerShell or Command Prompt:**
   - Navigate to your project directory:
   ```powershell
   cd C:\proj_dataVisu
   ```

2. **Initialize Git:**
   ```powershell
   git init
   ```

3. **Configure Git (if first time):**
   ```powershell
   git config --global user.name "Your Name"
   git config --global user.email "your.email@example.com"
   ```

---

### Step 5: Add Files to Git

1. **Check what files will be added:**
   ```powershell
   git status
   ```

2. **Add all files:**
   ```powershell
   git add .
   ```
   (This adds all files except those in .gitignore)

3. **Verify files are staged:**
   ```powershell
   git status
   ```
   (You should see files listed in green)

---

### Step 6: Create Your First Commit

1. **Commit the files:**
   ```powershell
   git commit -m "Initial commit: Data Visualization Dashboard"
   ```

   Or use a more descriptive message:
   ```powershell
   git commit -m "Initial commit: Dynamic Data Visualization Dashboard with Flask backend"
   ```

---

### Step 7: Connect to GitHub Repository

1. **Add the remote repository:**
   ```powershell
   git remote add origin https://github.com/your-username/repository-name.git
   ```
   Replace `your-username` and `repository-name` with your actual GitHub username and repository name.

   **Example:**
   ```powershell
   git remote add origin https://github.com/echaitanya/data-visualization-dashboard.git
   ```

2. **Verify the remote:**
   ```powershell
   git remote -v
   ```
   (Should show your repository URL)

---

### Step 8: Push to GitHub

1. **Push your code:**
   ```powershell
   git branch -M main
   git push -u origin main
   ```

2. **If prompted for authentication:**
   - **For HTTPS:** You may need to use a Personal Access Token
   - **For SSH:** You'll need to set up SSH keys (more advanced)

   **If authentication fails:**
   - GitHub no longer accepts passwords for HTTPS
   - You need to create a Personal Access Token:
     1. Go to GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
     2. Click "Generate new token (classic)"
     3. Give it a name and select scopes: `repo` (full control)
     4. Copy the token
     5. Use the token as your password when pushing

---

## Complete Command Sequence

Here's the complete sequence of commands (run in PowerShell):

```powershell
# Navigate to project directory
cd C:\proj_dataVisu

# Initialize Git
git init

# Configure Git (only needed once, replace with your info)
git config --global user.name "E Chaitanya"
git config --global user.email "your.email@example.com"

# Add all files
git add .

# Commit files
git commit -m "Initial commit: Dynamic Data Visualization Dashboard"

# Add remote repository (replace with your repository URL)
git remote add origin https://github.com/your-username/your-repo-name.git

# Push to GitHub
git branch -M main
git push -u origin main
```

---

## Troubleshooting

### Issue: "git is not recognized"
**Solution:** Install Git from https://git-scm.com/download/win and restart your terminal

### Issue: Authentication failed
**Solution:** 
- Use Personal Access Token instead of password
- Or set up SSH keys for authentication

### Issue: "remote origin already exists"
**Solution:**
```powershell
git remote remove origin
git remote add origin https://github.com/your-username/your-repo-name.git
```

### Issue: "failed to push some refs"
**Solution:**
```powershell
git pull origin main --allow-unrelated-histories
git push -u origin main
```

### Issue: Files not being ignored
**Solution:** Check your `.gitignore` file and ensure patterns are correct

---

## Updating Your Repository (After Making Changes)

Whenever you make changes to your project:

```powershell
# Navigate to project directory
cd C:\proj_dataVisu

# Check what changed
git status

# Add changed files
git add .

# Commit changes
git commit -m "Description of changes"

# Push to GitHub
git push
```

---

## Viewing Your Repository

After pushing, visit your GitHub repository:
- URL: `https://github.com/your-username/your-repo-name`
- You should see all your files there!

---

## Additional Tips

1. **Write Good Commit Messages:**
   - Be descriptive: "Added footer with developer name"
   - Not vague: "updated files"

2. **Commit Often:**
   - Commit after completing a feature or fixing a bug
   - Small, frequent commits are better than large ones

3. **Use .gitignore:**
   - Already configured to ignore:
     - `__pycache__/` folders
     - `uploads/` folder (user-uploaded files)
     - `.xlsx`, `.csv` files (data files)
     - Virtual environments

4. **README.md:**
   - Your README.md is already created
   - GitHub will display it on the repository homepage
   - Update it as needed

---

## Need Help?

- Git Documentation: https://git-scm.com/doc
- GitHub Help: https://help.github.com
- GitHub Desktop (GUI alternative): https://desktop.github.com

---

## Quick Reference

| Command | Description |
|---------|-------------|
| `git init` | Initialize Git repository |
| `git status` | Check status of files |
| `git add .` | Add all files to staging |
| `git commit -m "message"` | Commit changes with message |
| `git remote add origin URL` | Connect to GitHub repository |
| `git push -u origin main` | Push to GitHub |
| `git pull` | Pull latest changes from GitHub |
| `git log` | View commit history |

