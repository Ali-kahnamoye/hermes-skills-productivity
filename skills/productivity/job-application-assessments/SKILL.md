---
name: job-application-assessments
description: "Use when completing a hiring exercise or application."
version: 1.1.0
metadata:
  hermes:
    tags: [hiring, assessment, application, writing, review]
    category: productivity
---

# Job Application Assessments

Turn an employer's assessment brief (intake questions, candidate calls, a job
posting, an AI-use note, a video) into a complete, internally consistent
submission that follows the employer's own house style and policies.

## When to Use

- A hiring assessment, take-home exercise, or recruiter simulation arrives as
a brief with tasks, materials, and a submission checklist.
- The user asks for help answering an application form, writing a job
posting,
or preparing the video/script part of an application.
- A submitted draft comes back for review with corrections to apply.

## Procedure

1. **Extract every constraint before writing.** Read the whole brief once and
   list: word limits, item limits ("no more than 10"), required sections, the
   deadline, and every style or policy rule the employer supplied. House docs
   ("how we write postings") outrank your own taste for format; the brief
   outranks the house doc for content.
2. **Separate facts from requirements.** Anything not stated in the materials
   is not a fact. Do not add a contract type, a customer region, a timezone
   overlap, a daily tool habit, or a degree requirement the brief never gave.
   If the posting needs it, turn it into an intake question for the hiring
   manager instead of inventing it. A house-style note about keeping "degree
   lines" short is a formatting rule, not permission to add a degree
   requirement the brief never asked for.
3. **Write the submission as one Markdown file** on the Desktop, one section
   per task in the brief's order, using the brief's own task names. Deliver it
   as a file plus the short checklist of what only the user can supply.
4. **Re-tally every declared number.** Word limit (recommendation "under 100
   words"), line limit ("three lines or fewer"), item limit, required lines.
   Count with code, not by eye, and fix before delivering.
5. **Video tasks: build a recording kit, never a stand-in performance.** The
   brief asks for "you on camera," so do not synthesize the candidate's face or
   voice as the deliverable. Produce a timed script (opener about 90 s, one
   section per task, total inside the window) with `FILL IN` spots for bio,
   proof, why-company, and salary expectation; a self-contained HTML slide deck
   that shows the actual work; and a README with record, upload, and
   private-window test steps. Optionally render an AI-narrated reference cut
   watermarked `REFERENCE CUT — NOT FOR SUBMISSION` for timing practice. Full
   recipe: `references/video-kit.md`.

## Standing rules for this user

- Persian is the working language: write the employer submission in English,
  then give the user a Persian summary plus a Persian checklist file of what
  to hand in and what only he can provide.
- Never state the user's current or previous pay in any deliverable when a
  brief says not to, and drop a candidate's volunteered current pay from notes
  per policy. Expectations only.
- His background for cover text: BIM engineer (Revit, AutoCAD, SketchUp),
  developer (Rust, Python, PHP), and machine-learning work.

## Pitfalls

- **House style is checkable.** Banned words (rockstar, ninja, seamless,
  cutting-edge, unlock, game-changing) and "would this work on any AI company's
  homepage?" rewrite rules: run them as a pass over the final text.
- **One canonical title.** When the manager asks to post one job under several
  titles, keep one title and put the rest in keywords if house policy says so;
  note it in the intake lines rather than silently complying or refusing.
- **Contradictory manager notes get surfaced, not silently resolved.** When
  notes say "3+ years non-negotiable" and then "years matter less than holding
  a room", state which reading you took in one line.
- **Budget honesty beats star talent.** When a strong candidate is over the
  ceiling, quote the ceiling plainly and ask the manager; do not quietly
  stretch the band.
- **Don't cite tools you didn't use.** The AI-use note must match reality; if a
  second tool helped, say so, and keep it within the word cap.
- **A candidate's evidence beats a label.** In a hire recommendation, prefer
  the person who did the actual job, measured it, and admitted what failed over
  the one with the most years or the best paper profile.
- **Salary calls anchor on the job, not the candidate's number.** Quote the
  band, then give a number that reflects the role; never undercut to a
  candidate's low expectation or match an over-ceiling one.
- **Volunteered current pay stays out of the written notes.** Do not quote the
  figure and do not add a parenthetical saying you set it aside; a note that
  mentions it still records it. Show the policy in the video if useful.
- **Near-limit answers need slack and clean text.** Aim for roughly 90–96 words
  against a 100-word cap; hyphenated compounds and currency tokens count
  differently across graders. Keep the count in the user-facing checklist, not
  as a "95 words:" label inside the answer, where an automated count sweeps it
  in.
- **Never present a synthetic cut as the final video.** An AI-narrated,
  watermarked reference cut is a rehearsal aid only; the README must say so and
  the user must record their own camera and voice. Offer to edit their raw clip.
