# Day 2: What you need

Before you install anything, make sure you have these three things. All of them are free.

1. **A computer** running Windows, macOS or Linux.
2. **Node.js**, the program Playwright runs on.
3. **VS Code**, the editor where you write and run your tests.

You don't need to know TypeScript yet, you don't need a paid tool, and you don't need a test setup at work.
Every lesson runs on your own laptop.

## 1. Your computer

Playwright supports these systems:

| System | Versions |
|---|---|
| Windows | Windows 11 or newer, Windows Server 2019 or newer, or WSL (Linux inside Windows) |
| macOS | macOS 14 (Sonoma) or newer |
| Linux | Debian 12 or 13, Ubuntu 22.04, 24.04 or 26.04 (x86-64 or arm64) |

**How to check what you have:**

- **Windows:** open Settings, then System, then About.
- **Mac:** open the Apple menu, then About This Mac.
- **Linux:** type this in a terminal:

```bash
grep PRETTY_NAME /etc/os-release
```

On our machine it prints `PRETTY_NAME="Ubuntu 24.04.5 LTS"`.

## 2. Node.js

Node.js lets your computer run JavaScript outside a browser. Playwright is built on it, so every test you run goes
through Node. Node also comes with **npm**, the tool that downloads packages like Playwright.

Playwright works with **Node.js 22, 24 or 26**. All three are LTS versions. LTS means long-term support: it gets
fixes for years, so it is the safe pick.

**Do you already have it?** Open a terminal and type:

```bash
node -v
```

- You see `v22`, `v24` or `v26` at the start: you are ready. On our machine it prints `v24.22.2`.
- You see an older number, or "command not found": that's fine. Day 3 installs it.

## 3. VS Code

VS Code is a free code editor. It is where you will write your tests. It has a terminal built in, so you type commands
right next to your code. Playwright also has a VS Code extension that runs a test with one click. We set it up on day 4.

## 4. The terminal

A terminal is a window where you type commands instead of clicking. You only need three to start:

| Command | What it does |
|---|---|
| `node -v` | shows your Node.js version |
| `npm init playwright@latest` | sets up a new Playwright project (day 5) |
| `npx playwright test` | runs your tests |

## 5. Space and internet

Playwright downloads its own browsers: Chromium, Firefox, and WebKit (the engine behind Safari). You don't need to
install Chrome yourself. On our Linux machine, the browsers for Playwright 1.64 take about 1.2 GB. Keep some free space
and a good internet connection for the first install.

## Your checklist

- My system is on the list above.
- I ran `node -v` and wrote down what it said.
- I have some free space for the browsers.

Source: the system requirements on [playwright.dev](https://playwright.dev/docs/intro), checked on 16 December 2026.

## Next

Day 3: install Node.js, step by step.
