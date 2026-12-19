# Agent_Manager_Skills

[简体中文](README.md) | English

[![License](https://img.shields.io/badge/License-Apache_2.0-blue)](LICENSE)
![Domain](https://img.shields.io/badge/Domain-CS_Research-informational)
![Domain](https://img.shields.io/badge/Domain-Robotics-informational)
![Qoder](https://img.shields.io/badge/Qoder-supported-7B61FF)
![Claude Code](https://img.shields.io/badge/Claude_Code-supported-D97757)
![Codex](https://img.shields.io/badge/Codex-supported-10A37F)
![Skill Docs](https://img.shields.io/badge/Skill_Docs-Chinese-red)

A collection of skills that guide how coding agents work. Each skill lives in its own directory and can be installed independently.

These skills are intended for general computing and robotics research workflows, such as running experiments on local machines or GPU servers, training models, replacing methods, and organizing experiment records and results.

This README is available in English and Chinese. The skill instructions and reference files are currently written in Chinese.

## Skills

| Skill | Invocation | Purpose |
|---|---|---|
| [clean-replace](clean-replace/SKILL.md) | `/clean-replace` | Completely remove an old implementation when replacing a method, model, interface, or implementation approach, and update all references, configuration, tests, and documentation. Prohibits versioned copies, backups, compatibility layers, silent fallbacks, and verbose defensive code such as repeated field-by-field `isinstance` checks. Keeps script arguments minimal: new behavior switches require prior user approval, and the user sets the default behavior. Reviews project files individually before making changes and maintains a change index to narrow future reviews. Records each fact in one place, keeps state files current, avoids manually copying hashes into documentation, and puts temporary files in `.agents/tmp/`. Also helps organize projects with accumulated versions, duplicate records, and caches. |
| [env-first](env-first/SKILL.md) | Automatically applies to installation, download, and GPU-related tasks; can also be explicitly requested by name | Checks the machine environment before taking action, including GPU, CUDA, Python environments, package mirrors and proxies, disk space, server workspace locations, internet access, and shared data directories, then records the findings in the project's `AGENTS.md` or `CLAUDE.md`. Claims about the machine must be backed by command output. After a download failure, first checks whether the target exists and whether the version matches. Avoids unnecessary environments, damaging edits with `sed`, global configuration changes, caches in artifact directories, and reused container image tags. |
| [train-preflight](train-preflight/SKILL.md) | `/train-preflight` | Prepares for a full training run: estimates GPU memory and disk usage; measures peak GPU memory and throughput during training, evaluation, and checkpoint saving with smoke tests; maximizes throughput within the GPU memory target. Establishes baseline settings such as mixed precision, then finds the per-device batch size. When memory limits throughput, progressively considers gradient checkpointing, gradient accumulation, ZeRO/FSDP sharding, and offloading instead of relying only on batch size changes. Uses available GPU memory while retaining a safety margin agreed with the user. Sets up checkpoint recovery and verifies that interrupted training can resume. Parameters affecting only speed or memory may be adjusted independently; changes affecting training results require user approval. Prohibits silent OOM recovery that automatically reduces the batch size. |
| [paper-explainer](paper-explainer/SKILL.md) | `/paper-explainer` | Reads and explains papers from any field, starting with the overall problem and workflow, component roles, input/output contracts, and baseline bottlenecks, then explaining the changes, old/new comparison, concrete examples, and a one-sentence summary. Separates the overall task from a single component call and clarifies dependencies, parallelism, cache reuse, and training or evaluation signals. Explains terminology, formulas, and code in context, grounds claims in the original paper, and proactively corrects contradictions. |
| [paper-reproduction](paper-reproduction/SKILL.md) | Only when the user manually invokes `/paper-reproduction` | Guides paper reproduction in any field, including algorithms, systems, numerical simulation, data analysis, and machine learning. Explains methods, architecture, inputs/outputs, data sources, and whether training is needed; maps paper experiments and official README features for user scope confirmation. Applies env-first and train-preflight when relevant; aligns methods, actual data, computation or training, and official evaluation settings. Preserves experimental conditions where possible, obtains approval for deviations, and reports evidence-backed results and gaps, distinguishing full reproduction, partial validation, and transfer to new settings. |
| [paper-seminar-ppt](paper-seminar-ppt/SKILL.md) | `/paper-seminar-ppt` | Turns a paper the user has read into a 20–30 page academic seminar deck; the ppt-master skill must be installed first and is used alongside it. Fixes the page order (cover, optional TL;DR, motivation, contributions, pipeline, experiments, recent related work, conclusion and discussion); takes images only from the paper itself (figures, tables and passages in the PDF, plus images and screenshots from the project showcase page), cropped or captured rather than redrawn; writes for scholarly exchange, explaining the insight, the method, the motivation and evidence behind each experiment, and what transfers, without quizzes or acceptance criteria; supplies the ppt-master serial pipeline, the checker rules that fail most often (image registry, text-overflow estimator, sibling text runs, bounds), and the full renumbering procedure after inserting or removing a page. |
| [robot-debug-principles](robot-debug-principles/SKILL.md) | `/robot-debug-principles` | Often used to sort out rules and locate behavioral deviations before debugging on real robots; guides the design of algorithms whose behavior comes from hand-written expressions, constraints, and numerical solvers, including control, planning, scheduling, and optimization; ordinary deep-learning training is not the main use case. First clarifies the workflow and each rule's role, then discusses changes with the user. Keeps rules minimal, justified, effective, and verifiable. New rules require an explanation of purpose, assumptions, effects, and costs, followed by user approval before implementation. Avoids accumulating special cases or removing necessary and safety constraints merely to reduce rule count. Reports explain behavior rather than listing unexplained code identifiers. |

## Installation

Copy the entire directory of each skill you need into your agent's skills directory. For example, to install `clean-replace`:

```bash
# Qoder: available across all projects
cp -r clean-replace ~/.qoder/skills/

# Qoder: available only in the current project
cp -r clean-replace <project-root>/.qoder/skills/

# Claude Code
cp -r clean-replace ~/.claude/skills/
```

Keep the entire skill directory intact, including `SKILL.md` and any supporting files. Skills with reference files need those files in the same directory. Skills that contain only `SKILL.md` should also be installed in their own directories.

## Directory Structure

```text
Agent_Manager_Skills/
├── README.md               # Chinese overview
├── README.en.md            # English overview
├── LICENSE
├── clean-replace/
│   ├── SKILL.md            # Triggers, confirmation points, principles, workflow, checklist
│   ├── failure-modes.md    # Common failure modes
│   ├── rules.md            # Prohibitions, naming, tests, file growth
│   ├── scanning.md         # Phase B: file-by-file review; Phase C: change-list format
│   ├── change-index.md     # Change index (docs/agent-index/)
│   ├── artifacts.md        # Experiment artifact management
│   ├── records.md          # Record responsibilities, hashes, image tags, temporary files, cleanup
│   ├── asking-user.md      # When and how to ask the user
│   ├── verification.md     # Residual checks and final report format
│   └── examples.md         # Complete examples
├── env-first/
│   └── SKILL.md            # Environment checks, GPU/CUDA, Python, downloads, caches, servers
├── train-preflight/
│   ├── SKILL.md            # Triggers, memory targets, principles, confirmations, workflow, report, checklist
│   ├── estimation.md       # GPU memory components, three memory readings, multiple GPUs, disk budget
│   ├── smoke-test.md       # Execution checks, memory peaks, throughput, artifact locations
│   ├── tuning.md           # Batch-size tuning, related parameters, learning-rate relationships, guidance
│   └── resume.md           # What to save, how to save and restore, how to verify recovery
├── paper-explainer/
│   └── SKILL.md            # Paper reading: workflow, interfaces, baselines, changes, comparison, examples
├── paper-reproduction/
│   └── SKILL.md            # Paper reproduction: method, experiments, scope, environment, alignment, evidence, and result gaps
├── paper-seminar-ppt/
│   ├── SKILL.md            # Prerequisites (install ppt-master first), page order, non-negotiables, serial pipeline, adding/removing pages
│   ├── references/
│   │   └── pipeline-and-gotchas.md   # Commands, checker rules, native marker hash, image sourcing, renumbering, post-export checks
│   └── scripts/
│       ├── wrap_svg_text.py          # Wrap a paragraph into SVG lines with the checker's estimator
│       └── rehash_native_fallback.py # Re-stamp the fallback hash after editing a native chart or table
└── robot-debug-principles/
    └── SKILL.md            # Rule-based algorithm design: analyze, explain, agree, make minimal effective changes
```

## Adding a Skill

1. Create a directory at the repository root. Its name is the skill name and must use only lowercase letters, digits, and hyphens.
2. Add a `SKILL.md` file with YAML frontmatter at the beginning:

```markdown
---
name: skill-name
description: Describe what the skill does and when to use it, in the third person, within 1024 characters.
---
```

3. Keep the body of `SKILL.md` under 500 lines when possible. Move longer explanations into reference files in the same directory and link to them directly from `SKILL.md`, without nested reference chains.
4. Commands that need to be executed consistently can be placed in a `scripts/` subdirectory.
5. Add the skill to the table above.

## License

[Apache License 2.0](LICENSE)
