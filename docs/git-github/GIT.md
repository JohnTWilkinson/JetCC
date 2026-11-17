# Git
Git is a collaborative version control software that allows you to keep track of different versions of a project, as well as work on it easily with other people.

## Repositories
A folder that git keeps track of changes in is loosely called a "repository". This entire project is contained in one, meaning git is in charge of keeping track of how it changes. Our repository is stored on Github (they have the folder on a server), and we have copies of it that live on our individual computers.

When you work on the code, you work on the repository that lives on your machine.

### Cloning
To get your copy of the repository on your machine, you have to use git to "clone" it. This will create a folder that is essentially a duplicate of the one on Github for you to work on. Follow the instructions below for your workflow (Terminal or VS Code) to do this.

#### Terminal

---

Run one of the following commands, depending on which method you're using to access the repository.
HTTPS
```bash
git clone https://github.com/JohnTWilkinson/unnamed-shop-manager.git
```

SSH
```bash
git clone git@github.com:JohnTWilkinson/unnamed-shop-manager.git
```

GitHub CLI
```bash
gh repo clone JohnTWilkinson/unnamed-shop-manager
```

#### VS Code

---

From the start menu/a blank explorer window, press one of the "Clone Repository" buttons.
![VS Code screenshot showing clone buttons](../res/img/VS-Code-Clone.png)


Copy and paste the github URL (https://github.com/JohnTWilkinson/unnamed-shop-manager.git) into the prompt and press enter.
![VS Code screenshot showing clone URL](../res/img/VS-Code-Clone-URL.png)

Your system's file explorer will open and let you choose a location to place the code. Put it somewhere you'll remember, hopefully with your other programming projects that you've hopefully been organizing.... right?

VS Code will ask if you want to open the code/repository, press one of the "Open" buttons if you want to start working on it.

![VS Code screenshot showing open repo prompt](../res/img/VS-Code-Open-Repo.png)

---
---
---
You should now have the repository on your computer. Note that the repository has a (often hidden) folder called `.git/`, this is where git does its stuff, and it shouldn't be touched.

## Commits
**Git does not automatically track your changes.** When you add, remove, change, move, a file in the repository, or do any other change, git will notice it, but it will not start tracking it.

Git is centered around **Commits**, which are individual versions of the code that git has tracked and saved. When you clone the repository, you get the most recent commit (version of the code). To make changes, save them, and track them with git, you have to create a new commit that has your changes in them.

Commits are a bit like versioned programs. You have version 1.0 with a bunch of features, version 1.1 that added a new feature, version 1.1.1 that fixed a bug in the previous version, etc. Each version is similar to a commit in git.

![Image showing how git commits and history works](../res/diagrams/Git-Commit-History.png)

**To create a commit and save your changes with git,** you have to:
1. Make your changes
2. Stage them
3. Commit them

### Staging & Committing
When you make changes to the repository, you have to explicitely tell git to save them to the next commit you make. This is called **staging**.

When you first make a change, it is **unstaged**, meaning git knows about it, but is ignoring it. Unstaged changes can be easily lost if you pull from a remote, or switch branches.

To tell git to save the change next time you create a commit, you have to **stage** the change. Staged changes are still temporary, and aren't saved. Staged changes can be lost if you switch branches. Git will keep track of them for now though.

When you then **commit**, git will create and save a new version of the code that has your staged changes in it. Unstaged changes are still there (for now), but git has only saved the ones you staged and put into the commit. These changes are now safe. All commits have a message attached to them that describe their changes.

Follow the instructions below for your workflow to stage and commit your changes.

#### Terminal

---

Stage the files you changed, either individually with the first command, or all at once with the second.
```bash
git add <filename>
git add .
```

Commit your changes with:
```bash
git commit
```
This will open your text editor to let you write a message describing the commit (the changes you made).

If you want to just write the message in the terminal, do:
```bash
git commit -m "This is a description of the changes."
```

#### VS Code
To stage and commit changes, make sure you're in the **Source Control** panel, and then follow the steps below as shown in the screenshot.
1. Stage all your changes.
2. Write a message describing the changes you made.
3. Commit your changes.

![VS Code screenshot showing how to stage &commit changes](../res/img/VS-Code-Stage-Commit.png)

Note that you can also stage and unstage individual files by pressing the + or - buttons next to them in the source control panel. You can do this if you changed a file that's not related (and not needed) for the current change/commit.

## Branching
Git allows you to create **branches**, which are seperate versions of the repository that can be worked on individually. This feature is important for working as a team with others.

See [Branching](branching.md) for more details.

## Remotes
Git is designed to work even when multiple people have their own copies of the code on the same machine. Git manages this mainly through **remotes**, which are essentially links to other copies of the same repository on other machines.

See [Remotes](remotes.md) for more details.
