---
name: "resume-builder"
description: Walks through the exact steps for tailoring a resume to a given job description, conducting a gap analysis, and produce useful talking points only when asked. Use this whenever I share a job posting, JD, requisition, job link, or role and want my resume adapted, tuned, optimized, or "made a fit" for it - including phrasings like "here's a role, help me apply", "tailor my resume for this", "am I a fit for this?", "make my CV match this posting", or when I paste JD text or a careers-page URL alongside my intent to apply. Enhance the words in the CV to make it more suitable for the role. I've not enlisted all my skills in the role yet, when prompted also update skills in both resume and master resume. Also use when I ask for application talking points, an ATS score or keyword gap check against a posting, or ask which of my projects to feature for a role. Prefer this skill over ad-hoc editing so the tailoring stays consistent, honest, and grounded in my actual master resume and career profile.
---

# Resume Tailoring

This skill turns a job description into the following deliverables:
1. **Tailored Resume**
  - Only points taken from the master resume, polished to suit the role. The one exception is the flagged *probable additions* described under "Show how, with tech and numbers"
  - Resume points reordered, re-worded, and re-emphasized to match better with the JD's requirements 
  - The same exact format as the sample resume (`references/sample_resume.docx`, with `references/sample_resume.pdf` as the visual reference), delivered as a **`.pdf`**. It *must* fit on **exactly one page** (US Letter). Never let it spill onto a second page, no matter how senior the role or how long the master resume is.
  - A high ATS score: it must score **85+/100 with every supported must-have keyword present** on `scripts/ats_score.py` (Step 4), while still catching the attention of a hiring team member who is speed-scanning through (possibly hundreds of) resumes
2. **Gap Analysis**
  - A gap analysis of what is missing between the role's requirements/responsibilities and my skills/experience.
3. **Talking Points and Study Plan**
  - A set of 2-5 projects/stories from the master resume to prepare well. These should be chosen for their potential to impress the hiring team.
  - A set of 2-5 concepts/technologies/deep-dives that I should study to gain an edge in the interview process. This would partially be based off of the gap analysis above.
4. **Change Log**
  - A list of every change made relative to the master resume: keywords from the JD that were added, points reworded/reordered/cut, and sections added or moved.
  - The ATS score of the master resume vs. the tailored resume against this JD, with any keywords still missing and why.

The guiding principles throughout:
1. Reframe and reemphasize points from master resume only
2. Maximize my chances of being considered and hired for the role by describing my skills/experience in the JD's language
3. If a requirement isn't met, say so plainly in the gap analysis rather than papering over it


## Step 0 - Load the source material (always, first)

Read the following three reference files before doing anything else. They are the single source of truth; do not tailor from memory. Look for them first in files I've attached to the conversation (`/mnt/user-data/uploads/`), then under `/mnt/project/`, then under `references/` in this skill folder. The copies under `references/` may be blank templates with placeholders like `<Company>` or `FIRST_NAME` - if so, treat them as missing. If I've attached a resume (`.docx` or PDF) but no `master_resume.md`, use the attached resume as the master resume, and if it's a `.docx`, also treat it as `sample_resume.docx` for formatting. If you still can't find a resume, prompt me to provide one. `career_profile.md` is helpful but optional - if it's missing, proceed and note that the talking points are less personalized.

- `master_resume.md`: The full, comprehensive resume. Everything in the tailored output must trace back to something here.
- `career_profile.md`: The strategic context for my career including long-term and short-to-mid-term goals, target companies, strengths, weaknesses, and known gaps. This will drive the talking points later.
- `sample_resume.docx` and `sample_resume.pdf`: The layout template (the `.docx`) and its rendered look (the `.pdf`). If present, you will make sure that the outputted tailored resume's formatting matches them exactly. That includes how various pieces of information (such as job title, company name, timeline, location, key technologies, resume points, etc under Work Experience) are laid out. That also includes coverage of the different headings (Summary, Work Experience, Education, etc).


## Step 1 - Get and deconstruct the job description

Make sure you actually have the JD. If I give a URL, fetch it. If a requirement list is thin or missing, ask me to paste the full posting rather than guessing.

Then extract and write down (briefly) the following, because the rest of the process maps directly onto it:

- **Role + seniority** - title, level, and what that level implies about scope.
- **Must-haves** - the hard requirements the resume has to visibly satisfy.
- **Nice-to-haves** - differentiators worth surfacing if I have them.
- **Key Responsibilities** - what the person will actually do day to day.
- **Keywords / Hard Skills** - the specific tools, frameworks, and terms an ATS or a skimming recruiter will look for. Capture the *exact* wording.
- **Company Mission / Values / Soft Skills** - what the company cares about and how it talks about itself. This feeds the summary and shows genuine fit.
- **The Hidden Priority** - what problem is this hire actually meant to solve? Postings bury the real need; naming it lets the whole resume point at it.

### Build the ATS keyword file
ATS systems (Greenhouse, Ashby, Lever, Workday) and the recruiters searching them match on literal terms, so turn the deconstruction above into `jd_keywords.json` in the working folder. `scripts/ats_score.py` scores the resume against it in Step 4.

```json
{
  "target_title": "<the JD's exact job title, minus level words like Senior/Staff/II>",
  "keywords": [
    {"term": "Apache Spark", "tier": "must", "aliases": ["Spark", "PySpark"], "supported": true}
  ]
}
```
- **term** is the JD's exact wording (keep its hyphens, capitals, and slashes, e.g. "real-time", "CI/CD").
- **tier** is `must` (requirements, plus any tool named more than once or in the first lines of the posting), `nice` (preferred / bonus), or `soft` (soft skills and domain terms like "cross-functional", "stakeholders", "LLM evaluation").
- **aliases** are the acronym and long form and close variants a recruiter might search ("ETL" / "extract, transform, load"; "K8s" / "Kubernetes"). Keep aliases specific; a generic alias like "pipeline" inflates the score.
- **supported** starts `true`; Step 2 flips it to `false` for anything on the Gaps List.
- Aim for 15 to 35 keywords. Hard skills and tools matter most; skip filler like "fast-paced".


## Step 2 - Select resume points from the master resume (selection only)

Your job in this step is to **choose which points from the master resume will appear in the tailored resume - nothing more.** Do not reword, merge, trim, or reorder anything yet; that happens in the next step. **Do not write the resume yet.**

Work from the JD deconstruction (must-haves, nice-to-haves, keywords, hidden priority, etc) you got from step 1. For each candidate point, decide whether to select it based on the following criteria:

- **Relevance to a stated need.** Select a point if it supports a specific JD requirement, responsibility, or hidden priority. Record which requirement(s) each selected point maps to. Tag it as `must-have` or `nice-to-have` accordingly.
- **Anchors and differentiators.** Include a point if it establishes baseline credibility (seniority, leadership, education) or acts as a genuine differentiator - even if it doesn't explicitly map to a specific JD point. Tag it as `anchor` or `differentiator` accordingly.

### Guardrails
Keep the following things in mind as you work through this step:

- **Narrow ruthlessly.** Selection is mostly an act of *cutting*. A tailored resume is defined by what it leaves out; aim for a set that fits on a single page once written, not an exhaustive dump. **Fixed point budget per role:** current role **4 or 5** points, each earlier role **at most 3**, and any volunteer role **1**. Select enough candidates to fill these slots after merging, and no more.
- **Select, don't edit.** Copy each chosen point in its original wording and keep it attached to its source role/section and dates. Rewording/reordering is the next step's job.
- **Only select what exists.** Never select a point the master resume doesn't contain, and never quietly strengthen one during selection. If evidence isn't there, it's a gap.
- **Substance over keyword presence.** Do not select a point merely because it contains a JD keyword. Select for the underlying capability - a keyword-stuffed resume that passes an ATS but fails the interview is a bad trade.
- **Match the seniority signals.** Weight selection toward the scope the role expects (ownership/leadership/mentorship for senior/staff; hands-on delivery for junior). For example, don't foreground leadership for an IC-only role or bury it for a lead role.
- **Select like a mid-career engineer.** Prefer points that show scope beyond the candidate's own tasks: systems owned end to end, architecture decisions, platforms or standards other teams adopted, cross-team or research partnerships, people led, and business outcomes (cost, reliability, revenue, launch decisions). Skip points whose main content is a small task ("built a script", "wrote tests", "made a UI page") unless the JD specifically needs that skill. Never select internships, coursework, GPA, student government, clubs, or varsity sports; older roles follow the fixed point budget above.

### Outputs

This step will have two sets of outputs. **We are not writing the resume yet!**

#### Per-Section Table
Produce **one table per resume section** (Work Experience, Selected Projects, Education, Achievements, etc.).

For each section, output a table with exactly these columns:
```markdown
| Sub-heading | Resume point | Reason for selection | JD requirement |
|---|---|---|---|
```

Here's what should go into each column:
- **Sub-heading** - the specific source within the section: the exact job title/company for Work Experience, the specific project name for Selected Projects, the degree/course for Education, etc. This preserves provenance for the next step.
- **Resume point** - the selected point **verbatim** from the master resume. Do not reword, merge, or trim it here.
- **Reason for selection** - one or more of: `must-have`, `nice-to-have`, `anchor`, or `differentiator`.
- **JD requirement** - the specific JD requirement/responsibility/keyword the point maps to. For `anchor` and `differentiator` rows that intentionally aren't JD-matched, write `- (general credibility)` or `- (differentiator)` so it's clear the omission is deliberate, not an oversight.

Remember:
- One row per selected point. Give each section its own table even if it has only one row.
- You may omit a section's table only if nothing from it was selected.

Here's an example:
```markdown
**Work Experience**

| Sub-heading | Resume point | Reason for selection | JD requirement |
|---|---|---|---|
| <Company> — <Senior Title> | Cut deployment cycle time significantly by introducing automated pipelines | must-have | "Utilize CI/CD tools to set up automated pipelines" |
| <Company> — <Title> | Re-architected a core service from one stack to another, sustaining high throughput | must-have | "distributed systems in production" / <a named language or tool> |
| <Company> — <Junior/Grad Title> | Led a small team of junior engineers to ship a service as a REST API | anchor | — (general credibility: leadership/seniority) |
```

#### Gaps List
List the **gaps**, i.e., any point in the JD (must-haves as well as any important nice-to-have) that **nothing in the master resume maps to well**. These are drawn from the JD side, not from the resume side. For each gap, give one line:

- **<JD requirement>** - why nothing qualifies (no evidence, or only weak/adjacent evidence), and the best available near-miss if one exists (so the next step can decide whether to frame it as transferable or acknowledge it openly).

Be truthful and exhaustive when constructing this list. Do not pad this list to look thorough and do not omit a real gap to look stronger - its whole purpose is to make uncovered requirements visible for interview prep and portfolio planning.

Then set `"supported": false` in `jd_keywords.json` for every keyword on the Gaps List. A keyword counts as supported if any master-resume point or the master's skills list shows it (a tool listed only under the master's Skills is supported for the Skills section, though not for bullets).


## Step 3 - Draft content for the final tailored resume

### Draft the tailored content (reword, reorder, summarize)
The input to this step is the previous step's per-section tables. 

Your job here is to use the selected points in those tables to draft the actual resume points that will appear in the final tailored resume (do not think about how to lay them out visually yet; formatting is the next step). The goal is to draft resume points that have the highest chance of passing an ATS, or of  catching the attention of a human skimming through hundreds of resumes.

#### Reword
**Tune every work experience entry for this role, not just the current job.** Every selected point under every role (current, previous, older, and volunteer) is re-angled for this JD. Do not carry points over in the master's wording, or in the wording of a previous tailored resume, just because they were already good.

Rewrite each selected point. Stay truthful to what the master resume says - reword for emphasis and clarity, never to invent or inflate.

- **Cover JD keywords aggressively but honestly.** Work the JD's concrete skills, tools, and terms into the points wherever the candidate genuinely has them - this is the single biggest ATS lever. Never insert a keyword the master resume doesn't support.
- **Mirror the JD's phrasing only if the JD is clearly human-written.** First judge whether the JD looks AI-generated (tells: generic boilerplate, vague or oddly balanced responsibilities, filler phrasing, no company-specific detail, repetition). If it reads AI-generated, do **not** echo its sentence-level phrasing - it's noise and mirroring it can look off. Extract its keywords and requirements either way; do *phrase-matching* only for human-written JDs.
- **Lead with what this JD cares about.** The same point can be angled differently depending on the JD's focus. Put the aspect the JD weights most at the front of the sentence. E.g. for a point like "led development of a platform serving many models": if the JD is leadership-focused, foreground envisioning/scoping/driving the initiative; if it's delivery-focused, foreground the scale and the specific features built. Same facts, different emphasis.
- **One project, one point.** If two or more master points describe the same project or deliverable (e.g. a task-force launch and the data model built for it), merge them into one point. Never list the same project, pipeline, or metric twice under a role. Master comments marked `SAME PROJECT` flag known cases. A point may run up to **two sentences**, so merge instead of splitting. Split only when a single master point packs in unrelated accomplishments.
- **Fixed point counts per role.** The current role gets 4 or 5 points, each earlier role at most 3, and any volunteer role 1. If selection exceeds a role's count, merge related points (two sentences max) or cut the weakest; if it falls short, split a point that packs in two unrelated accomplishments or add the next strongest master point.
- **Show how, with tech and numbers.** Every point names the tech, method, or system used, and carries a number (scale, time, percentage, count), so a reader can see how it was implemented and how big it was. Pure description ("helps X do Y") is not enough.
- **No generic clauses; fill them with probable additions.** Every clause must say what was built and how. When the master resume gives a point no tech or number, or a clause is generic ("own its backend", "improving performance and reliability"), do not cut it. Add the most probable tool or number that fits the rest of the point and the role's known stack (e.g. a cache or vector store consistent with the pipeline described, a team size consistent with a volunteer lead role). Keep additions conservative and ordinary, never a headline metric. **Every probable addition must be listed** in the reply and in the Change Log's "Probable additions (confirm before submitting)" line, with the exact wording added, so I can confirm, correct, or remove it before applying.
- **No colons or hyphens in points.** Don't use colons, hyphens, en dashes, or em dashes anywhere inside a bullet, including in compound words. Write "human in the loop", "real time", "fault tolerant", "LLM as judge", or rephrase ("masks PII" rather than "PII-masked"). Write ranges with "to" ("1 week to under 5 minutes").
- **Preserve embedded links.** Master-resume points often carry markdown links (project repos, publications, articles, company/product pages). When you reword or split a point, keep every link and its destination intact, anchored to sensible text — the project / paper / article / company name, never a bare "here" or a raw URL. Keep them in markdown `[anchor](url)` form in the draft so the formatting step can render them. If a point is split, the link travels with the half it belongs to. Never drop a link to tidy a sentence, and never invent, guess, or alter a URL — carry it exactly as it appears in the master resume.
- **Bold the most relevant phrase in each point - selectively.** Bold the single most JD-relevant span (a metric, a tool, a scope word), not whole sentences. If everything is bold, nothing stands out; aim for <3 bolded spans per point so the eye lands on the proof points as it skims.

- **No short spill-over lines.** Every wrapped line of a point (and of the Summary) must fill **more than one third of the text width**. If a point would end with a short tail (e.g. a lone "regressions." or "**85%**." on its own line), tighten the wording so the point ends on the line above, or expand it truthfully so the last line is at least a third full. Prefer tightening. Step 4 verifies this on the rendered file.
- **Volunteer roles get one point, max.** Any volunteer role appears as **exactly one bullet of at most 3 lines** in the tailored resume. Merge its most JD-relevant facts into that single point; never list a second bullet for it. Mark volunteering in the company name, not the title, e.g. `Tech Lead | <Organization> (Volunteering)`.

#### ATS keyword placement
Work through `jd_keywords.json` while rewording, so the score in Step 4 passes on the first or second render instead of the fifth.

- **Every supported must-have lands in an Experience bullet**, at least once, in a sentence that shows it being used. A keyword that appears only in Skills scores lower with recruiters who search ATS records and reads as unproven to a human. Put the strongest must-haves in the first two bullets of the current role, which ATS previews and skimmers see first.
- **Use the JD's exact form once.** Write the term the way the JD writes it at least once, and spell out an acronym once where both forms are common ("Change Data Capture (CDC)", then "CDC"). Because points ban hyphens, place a hyphenated JD term ("real-time", "event-driven") in its exact form in the Skills section and write it unhyphenated in bullets.
- **Two to four mentions for core must-haves, no more.** One mention for nice-to-haves. Past five, it reads as stuffing; vary with the true underlying work instead.
- **Distribute, don't cluster.** Spread keywords across roles where the master supports them (e.g. Spark at both your current and previous role), since some ATS weight recency and how many roles show a skill.
- **Never add a `supported: false` keyword** anywhere, including Skills. Those go to the Gap Analysis.

#### Reorder
- **Within each sub-heading, most important point first.** Order points by relevance to the JD, not by how they appeared in the master resume.
- **Fixed section order: SUMMARY, EXPERIENCE, SKILLS, EDUCATION.** Summary is the first section, directly under the name/contact header, followed by Experience, then Skills, then Education, then any others. Do not move Projects or any other section above Experience. Keep jobs *within* Work Experience in reverse-chronological order (recruiters expect a readable timeline).

### Draft the Summary section (first section of the resume)
Write a professional summary that speaks directly to this role, **exactly 3 rendered lines** in the final resume (Step 4 verifies this). Lead with the years of experience and the strongest positioning, so "N+ years" lands in the first line.

- **Tune it fresh for every role; never reuse a summary verbatim.** The master resume's Summary Options and summaries from earlier tailored resumes are raw material only. Rebuild the summary for each JD: lead with the JD's must-haves, then use the most relevant evidence, in the JD's vocabulary where it is human-written. Anchor it to the **company values** and **hidden priority** identified earlier - it should read as if written for this team, foregrounding the 2-3 strengths they most need. Keep it truthful and consistent with the reworded points; do not claim anything the body can't back up.

- **Years of experience: one consistent "N+ years".** Whenever the summary states total experience, use the same "N+ years" figure from the master resume, regardless of what an older summary says.

- **Make it convincing for this JD, not a fixed template.** Before writing, name the JD's 2 to 3 core must-haves and its hidden priority, and build every clause around them. The summary has one job: persuade this hiring team that the candidate already does what they need. A phrase that is accurate but doesn't advance that case gets cut or reframed.

- **Include the target job title.** Open the summary with the JD's title wording where it truthfully describes the candidate (e.g. "Data infrastructure engineer with N+ years..." for a "Data Infrastructure Engineer" role). Many ATS rank on title match. Never change the actual job titles under Experience.

- **Describe the current role in the JD's terms.** Don't default to one fixed description of your current job. Describe it by the capability this JD wants: for a data platform role, lead with the pipelines and platform you run; for a streaming role, lead with ingestion scale; for an analytics role, lead with data modeling. Test each clause: would a hiring manager for *this* posting find it more convincing? If it only fits a different kind of role, rewrite it.

- **Pick the evidence per JD.** Choose the 1 to 2 strongest metrics for this JD's priorities (e.g. a cost cut for cost-focused roles, an alert reduction or recovery rate for reliability roles, adoption across teams for platform roles). Don't reuse the same metrics in every summary.

- **Say "currently", not "most recently".** When the summary refers to the present role (any role dated "– Present"), introduce it with "currently" (e.g. "currently building X at <Company>"). Never use "most recently" for a role that is still ongoing - it reads as if the role has ended.

### Draft the Skills section (always, 2 to 3 lines)
Add a **Skills** section immediately after Experience (before Education) on every tailored resume. It is the most reliable place for an ATS to find exact keyword forms, and it lets lower-value bullets that existed mainly to surface a keyword be cut.

- **Order each line by the JD.** Supported must-have terms first, in the JD's exact spelling, then nice-to-haves, then the remaining strongest skills from the master.
- **Keep it compact.** 2 to 3 rendered lines total. If the page is tight, shorten Skills before cutting a strong bullet.

- Categorize into **2-4 sub-sections** with sensible labels (e.g. one for cloud/infra skills like AWS, Kubernetes, Terraform; another for leadership skills like navigating ambiguity, project scoping and execution). Mix hard and soft skills as fits.
- **Every listed skill must be evidenced by a master-resume point.** This section is drawn from the actual skillset, not the JD. It must **not** look like a dump of the JD's requirements - a reviewer who cross-checks it against the bullets should find each skill demonstrated. If a JD skill isn't backed by the resume, it belongs in the gaps list, not here.
- Don't just restate bullet phrases - this is an at-a-glance index, complementary to the detailed points.

### Guardrails
- **Truthful reword only.** Rewording should change emphasis and vocabulary, never facts. If a rewrite would imply more scope, seniority, or depth than the master resume supports, pull it back.
- **Bold discipline.** Less than 3 bolded span per point; never bold a whole bullet. The fewer bold spans, the better.

### Read as mid-career, not early career
At mid-career, the page must read like someone who owns systems and makes calls, not someone who completes assigned tasks. Recruiters judge level in seconds from verbs, scope, and what fills the page.

- **Lead with ownership and decisions.** Open bullets with verbs that show who decided and owned: designed, owned, led, built (a system, not a task), set, moved, cut, replaced, chose. Never use assisted, helped, supported, participated in, worked on, contributed to, responsible for, involved in, tasked with, or learned.
- **Show scope beyond self in most bullets.** At least 60% of Experience bullets, and every one of the current role's first two, should name something bigger than the candidate's own output: a system owned end to end, a platform or standard other teams adopted, a team led, a decision it informed, or a business result. `check_seniority.py` enforces this.
- **State the why or the tradeoff where it fits.** Mid-career bullets show judgment: what was chosen over what, and why (e.g. "replaced static thresholds with rolling baselines", "moved low volume pipelines to DuckDB instead of Spark"). One or two of these per role beats another metric.
- **Prefer business and system metrics over activity counts.** Cost, reliability, latency, adoption, catch rate, and time saved for others read senior. Counts of tickets closed, tests written, or pages built read junior.
- **Compress the past.** The current role carries the page. Older roles keep to the fixed point budget and show the most senior scope from that time. No internships.
- **Summary is a positioning statement, not an objective.** It says what the candidate owns and is known for, never what they hope to learn. No "seeking", "eager", "opportunity to grow", "passionate", "motivated", or "hard working".
- **Education is one line per degree.** Degree, school, location, date. No coursework, GPA, honors, scholarships, capstones, student government, or sports.
- **Skills list depth, not basics.** Drop baseline tools any engineer at this level is assumed to know (Git, Jira, Agile, MS Office, HTML/CSS unless the JD is frontend), and never hedge ("familiar with", "exposure to").

### Write like a human
The finished resume must read as if an experienced engineer wrote it by hand, not as AI output. Recruiters increasingly skim past resumes that look machine-written, so this matters as much as keyword coverage.

- **Plain, specific verbs.** Say what was done: built, designed, owned, cut, moved, fixed, led. Avoid inflated or stock AI vocabulary: spearheaded, leveraged, utilized, orchestrated, championed, robust, seamless, cutting-edge, state-of-the-art, dynamic, innovative, pivotal, transformative, synergy, holistic, "drove impact", "in the ever-evolving landscape", "delve", "tapestry", "passionate about".
- **Vary the shape of the bullets.** Don't write every bullet as "Did X, doing Y, cutting Z by N%". Mix lengths and structures. Some bullets lead with the result, some with the system, some with the problem. No more than two bullets in a row should follow the same pattern.
- **Go easy on punctuation tells.** No colons or dashes inside points (see Reword). Outside points, keep em dashes to one or two in the whole resume. Avoid long semicolon chains, and don't join two unrelated accomplishments with a semicolon to make one bullet look fuller.
- **No reflexive lists of three.** Don't pad phrases into triplets ("scalability, security, and governance") unless all three things are real and specific to the point.
- **Keep the summary conversational.** Write it the way the candidate would describe themselves to a respected peer. No slogans, no taglines, and no mirrored "X, not just Y" constructions.
- **Natural numbers.** Keep metrics exactly as the master resume states them, and don't turn every bullet into a metric. A bullet with no number is fine if the work speaks for itself.
- **Echo the JD sparingly.** Matching the JD's phrasing is useful for a few key terms (Step 3's "Mirror the JD's phrasing" rule), but the resume should never read like the JD rewritten. If a sentence could be pasted back into the posting, reword it in the candidate's own voice.
- **Keep these human writing rules subordinate to truth.** They change wording and rhythm only, never facts, scope, or metrics.

### Output format
Produce a single **tailored resume draft** in structured markdown that the next step can lay out directly. Start with a short header block, then the content in final order:

    SECTION ORDER: <ordered section headings as they will appear: Summary, Experience, Skills, Education, then any others>
    SKILLS SECTION: added (always)
    KEYWORD CHECK: <supported must-haves not yet in a bullet, or "all placed">
    ESTIMATED LENGTH: <must be 1 page; if over, cut the lowest-relevance points before moving on>

    ## Summary   (always first)
    <final summary, tuned to this JD, exactly 3 rendered lines>

    ## Experience   (directly below Summary)
    ### <sub-heading carried verbatim from master: Title - Company>
    <dates | location - verbatim from master>
    *Tech: <verbatim tech line, if the master/sample uses one>*
    - <reworded point, most important first, with one **bolded** span>
    - <reworded point>

    ### <next sub-heading, reverse-chronological within Work Experience>
    ...

    ## Skills   (directly below Experience; always included)
    **<Category label>:** skill, skill, skill
    **<Category label>:** skill, skill, skill

    ## <next section, per SECTION ORDER>
    ...

Carry every sub-heading's metadata (title, company, dates, location, tech) verbatim from the master resume so the next step has everything it needs. Do the bolding here; the next step preserves it. Do not apply visual layout, fonts, or spacing - that's the next step.


## Step 4 - Format the final resume (deliverable 1)
Take the tailored resume draft from the previous step and render it into a polished, well-formatted resume file. This step is layout only - do not reword, re-order, re-bold, or add/remove content. The one exception: if the short-line or one-page checks below fail, go back to the Step 3 draft, fix the wording or cut there (truthfully), and re-render. If content genuinely doesn't fit the target layout, trim per the length rules already decided or flag it; never silently rewrite here.

### If `sample_resume.docx` is present
Inspect the layout of `sample_resume.docx` with the docx skill, and view `sample_resume.pdf` to see the intended rendered result, then replicate it exactly: how each Work-Experience entry arranges title / company / dates / location / tech / points (same line vs. stacked, alignment, which fields are bold or italic), the heading set and their order, fonts, sizes, spacing, and bullet style. Then pour the drafted content into that structure, build it as a `.docx` working file, and render it to **PDF**, which is the deliverable:
- **Copy the sample's *structure and style*, never its *words*.** The sample is a layout template - do not carry over its example company names, dates, or bullet text.
- **Mirror the sample's heading set where there's real content.** If the sample has a heading the tailored content doesn't fill, omit it gracefully - don't invent content to populate it. Map the drafted sections onto the sample's heading names.
- Preserve the bold emphasis from the previous step. The resume must fit on one page regardless of the sample's length.
- **Match the sample's exact formatting, spacing, and colors** - e.g. bold role/company lines, italic summary, blue hyperlinked contact links, bold inline metrics - so the tailored resume is visually indistinguishable from the original template. Verify by rendering the tailored PDF to images and comparing it with `sample_resume.pdf` before presenting.
- **Render links as live hyperlinks.** Convert every markdown link carried through from the draft into a real, clickable hyperlink in the `.docx`, and confirm the links stay clickable in the rendered PDF — not raw `[text](url)` syntax and not plain unlinked text. Use the docx skill's hyperlink support. If `sample_resume.docx` is present and shows a link style (e.g. underlined or colored anchor text), match it; otherwise use a clean, standard hyperlink style.

### One-page rule and heading style (always applies)
- **Fill the page.** The rendered resume should reach the bottom of the page with no visible blank space. Run `python scripts/check_page_fill.py <resume>.pdf`; it fails if the gap below the last line exceeds 0.3" beyond the bottom margin. Fill in this order: add the next most relevant selected points (within the fixed point budget per role), then expand a strong point truthfully into its second sentence (the tradeoff or the outcome), then a project sub-heading where the template uses them, then small spacing increases. Never fill with coursework, honors, or other student-era detail, and never pad with filler wording.
- **One page, always.** After rendering, check the page count (e.g. `pdfinfo`). If it is more than one page, go back and cut the lowest-relevance points (older roles first, then the weakest bullets of recent roles), then re-render. Only tighten spacing, margins (no smaller than 0.5"), or font size (no smaller than 10pt body) as a last resort after cutting. Never reword to make things fit.
- **Short-line check.** Run `python scripts/check_short_lines.py <resume>.pdf` after rendering. It lists every wrapped line narrower than one third of the text width. Fix each one in the draft (tighten the point so it ends on the previous line) and re-render until the check passes.
- **Point rules check.** Run `python scripts/check_points.py <resume>.docx`. It flags any role whose point count is off the fixed budget (current role 4 to 5, earlier roles at most 3, volunteer 1), any point longer than two sentences, and any colon, hyphen, or dash inside a point. Fix hits in the Step 3 draft and re-render.
- **Summary length check.** Run `python scripts/check_page_fill.py <resume>.pdf`, which also counts the Summary's rendered lines. It must be exactly 3. If it runs longer, condense the wording in the Step 3 draft; if shorter, add the next most convincing JD-specific evidence. Re-render after either fix.
- **Seniority check.** Run `python scripts/check_seniority.py <resume>.pdf`. It fails on junior verbs, objective-style summary wording, student-era content, skill hedges, or fewer than 60% of bullets showing scope beyond self, and warns on baseline tools in Skills and older roles with more than 2 bullets. Fix hits in the Step 3 draft and re-render.
- **Human-voice read-through.** Read the rendered resume top to bottom as a skeptical recruiter would. Search it for the banned words in "Write like a human", count its em dashes, and look for runs of bullets with the same structure. Fix any hits in the Step 3 draft and re-render.
- **Section order check.** Confirm the rendered order is SUMMARY, EXPERIENCE, SKILLS, EDUCATION.
- **Section headings in dark blue.** Render every section heading (SUMMARY, SKILLS, EXPERIENCE, EDUCATION, and any others) in a dark, professional navy: `#1F3864`. Keep them bold and all caps, and use the same color for the horizontal rule under each heading. Body text stays black; role/company lines stay black and bold. This overrides the sample's heading color if it differs.
- **Summary text centered.** Center-align the Summary paragraph (`<w:jc w:val="center"/>` in the paragraph properties; `alignment: AlignmentType.CENTER` in docx-js), matching the centered name and contact lines above it. Keep its italic style, size, and bold highlights. Only the Summary text is centered: the SUMMARY heading, Experience, Skills, and Education stay left-aligned. This overrides the sample's alignment if it differs. Center alignment does not change line wrapping, so the exactly-3-lines and short-line rules still apply.

### ATS-safe build and score (always applies)
A resume that looks right can still parse badly. Build it so the text an ATS extracts reads in the same order a human does:
- **Single column, no tables, text boxes, or columns** for body content. Put dates and locations on the role line with a right tab stop, not in a table cell. If the sample uses a table for layout, reproduce the look with tab stops instead.
- **Contact details in the document body**, never in the Word page header or footer (many ATS skip those). Keep email and phone as plain text, with links on the anchor text.
- **Standard heading words** exactly: SUMMARY, EXPERIENCE, SKILLS, EDUCATION. No creative labels.
- **Plain bullets and standard fonts** (the sample's font, or Calibri/Arial/Garamond). No icons, images, or symbols in place of words.
- **Dates as `Mon YYYY – Mon YYYY` / `Present`**, the same format on every role.
- **Real text layer.** Render with LibreOffice from the `.docx` so the PDF has selectable text, then run `pdftotext -layout <resume>.pdf -` and read it: the name, contact line, each role, and bullets must come out in order, with no merged columns or `(cid:` garbage.

Then score it:
```bash
python scripts/ats_score.py <resume>.pdf jd_keywords.json --min 85
```
It reports must-have and nice-to-have coverage, which must-haves appear only in Skills, title match, parseability, and repetition. **Pass bar: 85+ and no supported must-have missing.** On a fail, fix the Step 3 draft in this order and re-render: place missing supported must-haves into the most relevant bullet, move must-haves that sit only in Skills into a bullet, add missing exact forms to Skills, add the title to the summary, then fix any parseability note. Never reach the bar by adding a `supported: false` keyword. If it reports `CHECK HONESTY`, confirm the term really is in the master before keeping it. Also score the master resume (`ats_score.py <master_resume.md> jd_keywords.json`) for the before/after in Step 7. After any ATS fix, rerun the one-page, page-fill, short-line, and point checks above.

### If no `sample_resume.docx` is present
Format cleanly in the master resume's own markdown style, then offer to render it to PDF.

### Output format
Save the result as a **new PDF** (e.g. `<UserName>_Resume_<Company>_<Role>.pdf`) and present only the PDF. Keep the `.docx` as a working file in the scratch folder; share it only if I ask for it. **Never** overwrite the master resume or the sample. 


## Step 5 - Produce the Gap Analysis (deliverable 2)
The earlier Gaps List was a raw, JD-side inventory of uncovered requirements. This step turns it into the second **deliverable**: a candid, useful read of where I stand against this specific role, written for my own preparation. This is not a document anyone else sees, so total honesty is the best policy.

Start from the Gaps List. For each gap, and for the role as a whole:
- **Rate the severity.** Sort gaps into the following categories, (these will drive the study plan in the next step):
  - `dealbreaker`: A core must-have with no credible story
  - `soft gap`: Adjacent/transferable evidence exists; it's a framing problem, not an absence
  - `cosmetic`: A keyword or nice-to-have that rarely gets probed.
- **Name the likely interview exposure.** For each meaningful gap, state the question an interviewer would ask that would surface it.
- **Give the honest near-miss.** Where I have adjacent evidence, name it and say plainly how far it stretches and where it stops. Clearly distinguish between something I can frame as transferable and something I'd be overclaiming.

### Output format
```markdown
    ## Gap Analysis

    **Overall read:** <2-3 sentence verdict; realistic / stretch / long-shot, tied to role purpose>

    | JD requirement | Severity | Best near-miss (how far it stretches) | Likely interview probe |
    |---|---|---|---|
    | <requirement> | dealbreaker / soft / cosmetic | <evidence + where it stops, or "none"> | <the question that exposes it> |

    **Framing guidance:** <which gaps to present as transferable vs. acknowledge openly, in 2-4 lines>
```


## Step 6 - Produce talking points and a study plan (deliverable 3)
This is the deliverable that gives me an edge, so feel free to be creative, opinionated, and subjective. However, ground the output in the following three things:
1. The tailored resume
2. The Gap Analysis (produced in the previous step)
3. **Fresh research on the company's current direction.**

### First, research the company (required)
Web-search the company before writing this section - do not rely on the JD or on stale knowledge. Look for what's happened recently and what the team actually cares about right now:
- Recent launches, product bets, funding, and public roadmap or blog/engineering posts.
- The team's or org's technical direction (what they're building toward, what problems they keep talking about publicly).
- The interviewers' or team's stated values and any recent talks, papers, or posts by people on it.
- Anything signaling *what would impress this specific team* - the technical taste, scale, or philosophy they reward.

Use this to make the prep specific to *this* company at *this* moment, not generic. Cite what you find so the candidate can read further. If searches come back thin, say so and lean on the JD + Gap Analysis rather than inventing a direction.

### Talking points - 2-5 stories to prepare well
Pick 2-5 stories/projects **from the master resume** with the highest potential to impress *this* team, informed by the research. For each:
- Name the story, as well as the JD requirement or company priority it maps to.
- Give the angle: what to emphasize and why it resonates with what this team values right now (e.g. if the company is pushing reliability at scale, foreground the uptime/latency story; if they're research-forward, foreground the from-scratch/experimental work).
- Note the trap: the follow-up that could go badly, and how to stay honest under it.
- If there are no relevant stories, don't try to force things here - 2 high quality stories is better than 5 mediocre ones.

Be selective and opinionated - 2-5 well-chosen stories the candidate can tell cold beats
a long list. It's fine to say "lead with this one."

### Study plan - 2-5 things to sharpen before interviewing
Choose 2-5 concepts / technologies / deep-dives that would give me an edge in an interview setting. Draw these from:
1. The Gap Analysis (prioritize dealbreaker and soft gaps that are learnable in the available time)
2. The company's current technical direction as determined from your research (topics likely to come up because they're what the team members think about all day).

For each:
- Say why it matters for *this* interview (which gap it closes or which company priority it maps to).
- Give a concrete, bounded way to get conversant fast - the specific thing to read, build, or be able to explain, not "study distributed systems."

### Weekend project (conditional - only for a serious, demonstrable skill gap)
If the Gap Analysis surfaced a serious skill gap that a small artifact could *credibly* close, propose a weekend project that I can build to learn & demonstrates that skill. Be specific about the scope of the project, and tie the scope directly to the skill gap it's meant to address. 

If there is no obvious skill gap, say so and skip this. **Do not manufacture a project.**

### Output format
```markdown
    ## Talking Points & Study Plan

    **What this company is focused on right now:** <3-5 sentences from research, with citations>

    ### Talking points
    1. **<Story / project>** → lands on <JD req / company priority>
       - Angle: <what to emphasize, why it resonates now>
       - Trap: <the risky follow-up + how to stay honest>
    2. ...

    ### Study plan
    1. **<Concept / tech>** — <why it matters for this interview> → <the bounded way to get conversant>
    2. ...

    ### Weekend project   (include only if a serious gap warrants it)
    **<Project name>** — closes <gap>. <1-3 sentences: what to build, what it demonstrates, honest scope.>
```


## Step 7 - Enlist the changes (deliverable 4)
Close by listing the changes made to the resume, so I can review them quickly and confirm everything is still honest.

### Output format
```markdown
    ## Changes Made

    **JD keywords added:** <comma-separated list of keywords now present that weren't in the master resume's wording, each backed by an existing point>
    **Probable additions (confirm before submitting):** <each tool or number added that is not in the master resume, with the point it was added to; "none" if none>
    **Keywords deliberately not added:** <JD keywords left out because the master resume doesn't support them - these are in the Gap Analysis>
    **ATS score:** master <N>/100 → tailored <N>/100 (raw JD match <N>%); still missing: <supported terms not placed and why, or "none">

    | Section / sub-heading | Change | Before (master) | After (tailored) |
    |---|---|---|---|
    | <e.g. Work Experience - Company> | reworded / reordered / split / cut / added section | <original wording or "—"> | <new wording or "—"> |
```
Keep "Before" and "After" short (truncate long points). Include cut points so I can see what was left out.
