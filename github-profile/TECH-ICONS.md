# Technology icon kit

Two ways to add a technology to `README.md` so it arrives with its official logo. No image files to download, no colour picking.

---

## 1 · The one-line strip (fastest)

`skillicons.dev` takes a comma-separated list of slugs and returns a row of real brand icons:

```html
<img src="https://skillicons.dev/icons?i=ts,py,go,react,nextjs,tailwind&theme=dark&perline=7" />
```

Change the list and the icons follow. `perline` is how many sit on one line; `theme=dark` gives the dark tiles that suit this README.

That is the mechanism behind **— THE STACK** in the README. To add Rust and Kubernetes:

```html
<img src="https://skillicons.dev/icons?i=ts,py,go,react,nextjs,tailwind,rust,kubernetes&theme=dark&perline=8" />
```

Full slug list: `skillicons.dev` — the slug is almost always the name lowercased with no dots or spaces (`Next.js → nextjs`).

---

## 2 · Per-project chips (one technology, with its label)

A shields.io badge: template is

```
https://img.shields.io/badge/<LABEL>-<COLOR>?style=flat-square&logo=<LOGO>&logoColor=white
```

Spaces in `<LABEL>` are `%20`, literal hyphens are `--`, and `&` is `%26`. Copy one from the table below and change the word.

### Languages

| Technology | Slug | Chip |
|:--|:--|:--|
| TypeScript | `ts` | `![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white)` |
| JavaScript | `js` | `![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=0D1117)` |
| Python | `py` | `![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)` |
| Go | `go` | `![Go](https://img.shields.io/badge/Go-00ADD8?style=flat-square&logo=go&logoColor=white)` |
| Rust | `rust` | `![Rust](https://img.shields.io/badge/Rust-0D1117?style=flat-square&logo=rust&logoColor=white)` |

### Frontend

| Technology | Slug | Chip |
|:--|:--|:--|
| React | `react` | `![React](https://img.shields.io/badge/React-0D1117?style=flat-square&logo=react&logoColor=61DAFB)` |
| Next.js | `nextjs` | `![Next.js](https://img.shields.io/badge/Next.js-0D1117?style=flat-square&logo=nextdotjs&logoColor=white)` |
| Vue | `vue` | `![Vue](https://img.shields.io/badge/Vue-4FC08D?style=flat-square&logo=vuedotjs&logoColor=white)` |
| Svelte | `svelte` | `![Svelte](https://img.shields.io/badge/Svelte-FF3E00?style=flat-square&logo=svelte&logoColor=white)` |
| Tailwind CSS | `tailwind` | `![Tailwind CSS](https://img.shields.io/badge/Tailwind%20CSS-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white)` |
| Sass | `sass` | `![Sass](https://img.shields.io/badge/Sass-CC6699?style=flat-square&logo=sass&logoColor=white)` |
| Vite | `vite` | `![Vite](https://img.shields.io/badge/Vite-646CFF?style=flat-square&logo=vite&logoColor=white)` |

### Backend

| Technology | Slug | Chip |
|:--|:--|:--|
| Node.js | `nodejs` | `![Node.js](https://img.shields.io/badge/Node.js-339933?style=flat-square&logo=nodedotjs&logoColor=white)` |
| Express | `express` | `![Express](https://img.shields.io/badge/Express-0D1117?style=flat-square&logo=express&logoColor=white)` |
| FastAPI | `fastapi` | `![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)` |
| Django | `django` | `![Django](https://img.shields.io/badge/Django-092E20?style=flat-square&logo=django&logoColor=white)` |
| Flask | `flask` | `![Flask](https://img.shields.io/badge/Flask-0D1117?style=flat-square&logo=flask&logoColor=white)` |
| GraphQL | `graphql` | `![GraphQL](https://img.shields.io/badge/GraphQL-E10098?style=flat-square&logo=graphql&logoColor=white)` |

### Data

| Technology | Slug | Chip |
|:--|:--|:--|
| PostgreSQL | `postgres` | `![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white)` |
| MySQL | `mysql` | `![MySQL](https://img.shields.io/badge/MySQL-4479A1?style=flat-square&logo=mysql&logoColor=white)` |
| MongoDB | `mongodb` | `![MongoDB](https://img.shields.io/badge/MongoDB-47A248?style=flat-square&logo=mongodb&logoColor=white)` |
| Redis | `redis` | `![Redis](https://img.shields.io/badge/Redis-DC382D?style=flat-square&logo=redis&logoColor=white)` |
| Prisma | `prisma` | `![Prisma](https://img.shields.io/badge/Prisma-2D3748?style=flat-square&logo=prisma&logoColor=white)` |
| Supabase | `supabase` | `![Supabase](https://img.shields.io/badge/Supabase-3ECF8E?style=flat-square&logo=supabase&logoColor=0D1117)` |
| Firebase | `firebase` | `![Firebase](https://img.shields.io/badge/Firebase-FFCA28?style=flat-square&logo=firebase&logoColor=0D1117)` |

### Infrastructure

| Technology | Slug | Chip |
|:--|:--|:--|
| Docker | `docker` | `![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)` |
| Kubernetes | `kubernetes` | `![Kubernetes](https://img.shields.io/badge/Kubernetes-326CE5?style=flat-square&logo=kubernetes&logoColor=white)` |
| AWS | `aws` | `![AWS](https://img.shields.io/badge/AWS-0D1117?style=flat-square&logo=amazonaws&logoColor=FF9900)` |
| Google Cloud | `gcp` | `![Google Cloud](https://img.shields.io/badge/Google%20Cloud-4285F4?style=flat-square&logo=googlecloud&logoColor=white)` |
| Vercel | `vercel` | `![Vercel](https://img.shields.io/badge/Vercel-0D1117?style=flat-square&logo=vercel&logoColor=white)` |
| Netlify | `netlify` | `![Netlify](https://img.shields.io/badge/Netlify-00C7B7?style=flat-square&logo=netlify&logoColor=0D1117)` |
| Cloudflare | `cloudflare` | `![Cloudflare](https://img.shields.io/badge/Cloudflare-F38020?style=flat-square&logo=cloudflare&logoColor=white)` |
| Terraform | `terraform` | `![Terraform](https://img.shields.io/badge/Terraform-7B42BC?style=flat-square&logo=terraform&logoColor=white)` |
| GitHub Actions | `githubactions` | `![GitHub Actions](https://img.shields.io/badge/Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white)` |

### Tooling

| Technology | Slug | Chip |
|:--|:--|:--|
| Git | `git` | `![Git](https://img.shields.io/badge/Git-F05032?style=flat-square&logo=git&logoColor=white)` |
| GitHub | `github` | `![GitHub](https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white)` |
| Figma | `figma` | `![Figma](https://img.shields.io/badge/Figma-F24E1E?style=flat-square&logo=figma&logoColor=white)` |
| Stripe | `stripe` | `![Stripe](https://img.shields.io/badge/Stripe-635BFF?style=flat-square&logo=stripe&logoColor=white)` |
| Jest | `jest` | `![Jest](https://img.shields.io/badge/Jest-C21325?style=flat-square&logo=jest&logoColor=white)` |
| Vitest | `vitest` | `![Vitest](https://img.shields.io/badge/Vitest-6E9F18?style=flat-square&logo=vitest&logoColor=white)` |
| Playwright | `playwright` | `![Playwright](https://img.shields.io/badge/Playwright-2EAD33?style=flat-square&logo=playwright&logoColor=white)` |

---

## If an icon does not appear

The logo name comes from the **Simple Icons** catalogue, which occasionally renames an entry (`amazonaws` became `amazonwebservices`, for example). If a chip shows text with no logo, look the technology up at `simpleicons.org`, take the slug from its URL, and swap it into `logo=`.

Both services are free and need no account. If either is ever unreachable, the badge degrades to plain text or a broken-image frame — nothing else in the README depends on them.
