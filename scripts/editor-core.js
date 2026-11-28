/* Reads README.md into a small model and writes it back.
 *
 * Pure logic: no DOM, no network, no build step. It runs in the browser and,
 * for the round-trip test, under Node:
 *
 *     node scripts/test-editor-core.js
 *
 * The contract is that parse() followed by applyModel() returns the original
 * text byte for byte. Anything the model does not own (the hero, THE STACK,
 * the SIGNALS markers, the footer) is passed through untouched.
 */
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.ProfileCore = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  const ICON_SLUGS = {
    "JavaScript": "js", "TypeScript": "ts", "HTML": "html", "CSS": "css",
    "Python": "py", "Go": "go", "Rust": "rust", "Java": "java", "PHP": "php",
    "Kotlin": "kotlin", "Swift": "swift", "Dart": "dart", "Ruby": "ruby",
    "React": "react", "Next.js": "nextjs", "Vue": "vue", "Svelte": "svelte",
    "Tailwind CSS": "tailwind", "Sass": "sass", "Vite": "vite", "Bootstrap": "bootstrap",
    "Node.js": "nodejs", "Express": "express", "FastAPI": "fastapi",
    "Django": "django", "Flask": "flask", "GraphQL": "graphql", "Laravel": "laravel",
    "MySQL": "mysql", "PostgreSQL": "postgres", "MongoDB": "mongodb",
    "Redis": "redis", "Prisma": "prisma", "Supabase": "supabase",
    "Firebase": "firebase", "SQLite": "sqlite",
    "Docker": "docker", "Kubernetes": "kubernetes", "AWS": "aws",
    "Google Cloud": "gcp", "Vercel": "vercel", "Netlify": "netlify",
    "Cloudflare": "cloudflare", "Terraform": "terraform",
    "GitHub Actions": "githubactions", "Git": "git", "GitHub": "github",
    "Figma": "figma", "Stripe": "stripe", "Jest": "jest", "Vitest": "vitest",
    "Playwright": "playwright", "VS Code": "vscode"
  };

  const BADGE_COLORS = ["066C7B", "0E4B54", "6E7681"];
  const PROJECT_HEAD = /<a name="[^"]+"><\/a>\n### <samp>\d+<\/samp>&nbsp; /g;
  const PROJECT_HEAD_ONE = /^<a name="([^"]+)"><\/a>\n### <samp>(\d+)<\/samp>&nbsp; (.+)\n/;
  const BADGE = /!\[([^\]]*)\]\(https:\/\/img\.shields\.io\/badge\/(.+?)-([0-9A-Fa-f]{6})\?style=flat-square&labelColor=0D1117\)/;
  const SOCIAL = /<a href="([^"]*)"><img src="https:\/\/img\.shields\.io\/badge\/(PORTFOLIO|LINKEDIN|EMAIL|GITHUB)-/g;
  const CONTACT_LINE = /^\[[^\]]+\]\([^)]*\)(?:\s*&nbsp;·&nbsp;\s*\[[^\]]+\]\([^)]*\))+$/m;
  const LINK = /\[([^\]]+)\]\(([^)]+)\)/g;
  const STACK_LINE = /^>\s+(.+)$/;

  function slugify(title, fallback) {
    const slug = String(title || "").toLowerCase()
      .replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");
    return slug || fallback;
  }

  function encodeLabel(label) {
    return String(label).toUpperCase()
      .replace(/%/g, "%25").replace(/&/g, "%26").replace(/ /g, "%20");
  }

  function badgeMarkdown(label, color, enc) {
    const text = String(label || "LABEL").trim().toUpperCase();
    return "![" + text + "](https://img.shields.io/badge/" + (enc || encodeLabel(text)) +
      "-" + color + "?style=flat-square&labelColor=0D1117)";
  }

  function iconStrip(stack) {
    const slugs = stack.map(function (name) {
      return ICON_SLUGS[name] || name.toLowerCase().replace(/[^a-z0-9]/g, "");
    });
    return { slugs: slugs.join(","), names: stack.join(", ") };
  }

  function parseBlock(chunk) {
    const head = PROJECT_HEAD_ONE.exec(chunk);
    if (!head) throw new Error("unrecognised project block:\n" + chunk.slice(0, 120));

    const rest = chunk.slice(head[0].length);
    const lines = rest.split("\n");
    const badges = [];

    lines.forEach(function (line) {
      const found = BADGE.exec(line.trim());
      if (found) {
        badges.push({ label: found[1], enc: found[2], color: found[3].toUpperCase() });
      }
    });

    let i = 0;
    while (i < lines.length && (!lines[i].trim() || lines[i].startsWith("!"))) i++;

    let headline = "";
    if (i < lines.length && lines[i].startsWith("**") && lines[i].trim().endsWith("**")) {
      headline = lines[i].trim().slice(2, -2);
      i++;
    }

    const prose = [];
    let paragraph = [];
    for (; i < lines.length; i++) {
      const line = lines[i];
      if (line.startsWith("> ")) break;
      if (!line.trim()) {
        if (paragraph.length) { prose.push(paragraph.join(" ")); paragraph = []; }
      } else {
        paragraph.push(line.trim());
      }
    }
    if (paragraph.length) prose.push(paragraph.join(" "));

    let stack = [];
    let details = "";
    let source = "";
    let live = "";

    for (; i < lines.length; i++) {
      const line = lines[i];
      if (line.startsWith("> ") && !stack.length) {
        const names = [];
        const tick = /`([^`]+)`/g;
        let match;
        while ((match = tick.exec(line))) {
          const name = match[1].trim();
          if (name) names.push(name);
        }
        stack = names;
        const tail = /—\s*\*(.+)\*\s*$/.exec(line);
        details = tail ? tail[1].trim() : "";
      }
      let link;
      LINK.lastIndex = 0;
      while ((link = LINK.exec(line))) {
        if (link[1].startsWith("Source")) source = link[2];
        else if (link[1].startsWith("Live")) live = link[2];
      }
    }

    return {
      slug: head[1],
      number: head[2],
      title: head[3].trim(),
      badges: badges,
      headline: headline,
      prose: prose,
      stack: stack,
      details: details,
      source: source,
      live: live
    };
  }

  function parse(text) {
    const social = {};
    SOCIAL.lastIndex = 0;
    let found;
    while ((found = SOCIAL.exec(text))) social[found[2].toLowerCase()] = found[1];

    const heads = [];
    PROJECT_HEAD.lastIndex = 0;
    let head;
    while ((head = PROJECT_HEAD.exec(text))) heads.push(head.index);
    if (!heads.length) throw new Error("no project entries found in README.md");

    const end = text.indexOf('<a name="stack"></a>');
    if (end < 0) throw new Error('missing <a name="stack"></a> marker');
    const region = text.slice(heads[0], end);

    const bounds = [];
    PROJECT_HEAD.lastIndex = 0;
    while ((head = PROJECT_HEAD.exec(region))) bounds.push(head.index);
    bounds.push(region.length);

    const projects = [];
    for (let i = 0; i < bounds.length - 1; i++) {
      const chunk = region.slice(bounds[i], bounds[i + 1]).replace(/^\n+|\n+$/g, "");
      projects.push(parseBlock(chunk));
    }

    const contactMatch = CONTACT_LINE.exec(text);
    const contact = [];
    if (contactMatch) {
      let link;
      LINK.lastIndex = 0;
      while ((link = LINK.exec(contactMatch[0]))) contact.push({ text: link[1], url: link[2] });
    }

    return {
      social: {
        portfolio: social.portfolio || "",
        linkedin: social.linkedin || "",
        email: (social.email || "").replace(/^mailto:/, ""),
        github: social.github || ""
      },
      contact: contact,
      projects: projects,
      badgeColors: BADGE_COLORS,
      iconSlugs: ICON_SLUGS
    };
  }

  function renderBlock(project, index, slug) {
    const number = String(index).padStart(2, "0");
    const anchor = slug || project.slug || slugify(project.title, "project-" + number);
    const stack = (project.stack || []).map(function (name) { return name.trim(); })
      .filter(Boolean);
    const ticks = stack.map(function (name) { return "`" + name + "`"; }).join(" ") || "`Something`";
    const details = String(project.details || "").trim();
    const stackLine = "> " + ticks + (details ? " — *" + details + "*" : "");
    const icons = iconStrip(stack);

    const links = [];
    if (String(project.source || "").trim()) links.push("**[Source →](" + project.source.trim() + ")**");
    if (String(project.live || "").trim()) links.push("**[Live site →](" + project.live.trim() + ")**");

    const badges = (project.badges || [])
      .filter(function (badge) { return String(badge.label || "").trim(); })
      .map(function (badge) { return badgeMarkdown(badge.label, badge.color || BADGE_COLORS[0], badge.enc); });

    const prose = (project.prose || []).map(function (p) { return String(p).trim(); })
      .filter(Boolean);

    return [
      '<a name="' + anchor + '"></a>',
      "### <samp>" + number + "</samp>&nbsp; " + String(project.title || "").trim(),
      "",
      badges.join("\n"),
      "",
      "**" + String(project.headline || "").trim() + "**",
      "",
      prose.join("\n\n"),
      "",
      stackLine,
      "",
      '<img height="32" src="https://skillicons.dev/icons?i=' + icons.slugs +
        '&theme=dark" alt="' + icons.names + '" />',
      "",
      "<br/>",
      "",
      links.join(" &nbsp;·&nbsp; "),
      "",
      "<br/>"
    ].join("\n");
  }

  function applyModel(model, text) {
    const social = model.social || {};
    const hrefs = {
      PORTFOLIO: social.portfolio || "",
      LINKEDIN: social.linkedin || "",
      EMAIL: social.email ? "mailto:" + social.email : "",
      GITHUB: social.github || ""
    };

    let out = text.replace(SOCIAL, function (whole, href, name) {
      return '<a href="' + (hrefs[name] || href) +
        '"><img src="https://img.shields.io/badge/' + name + "-";
    });

    const contact = model.contact || [];
    if (contact.length) {
      const line = contact.map(function (item) {
        return "[" + String(item.text || "").trim() + "](" + String(item.url || "").trim() + ")";
      }).join(" &nbsp;·&nbsp; ");
      out = out.replace(CONTACT_LINE, function () { return line; });
    }

    const projects = model.projects || [];
    const used = {};
    const blocks = projects.map(function (project, i) {
      let anchor = String(project.slug || "").trim() ||
        slugify(project.title, "project-" + String(i + 1).padStart(2, "0"));
      const base = anchor;
      let n = 2;
      while (used[anchor]) { anchor = base + "-" + n; n++; }
      used[anchor] = true;
      return renderBlock(project, i + 1, anchor);
    }).join("\n\n");

    PROJECT_HEAD.lastIndex = 0;
    const first = PROJECT_HEAD.exec(out);
    const end = out.indexOf('<a name="stack"></a>');
    if (!first || end < 0) throw new Error("README.md is missing its project or stack anchor");
    return out.slice(0, first.index) + blocks + "\n\n" + out.slice(end);
  }

  return {
    parse: parse,
    applyModel: applyModel,
    renderBlock: renderBlock,
    slugify: slugify,
    ICON_SLUGS: ICON_SLUGS,
    BADGE_COLORS: BADGE_COLORS
  };
});
