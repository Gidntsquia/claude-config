# Which tasks need a build-judge-keep-best loop

Answers: Which kinds of task benefit from a worker/judge converging loop, which do not, a rule a planner can apply to decide a plan needs it, what a model judge can perceive (images, video, audio, game feel).

Researched 2026-12-12, about 9:46 AM ET, by the researcher (external tier). Companion: `converging-loop-outside.md`.

## Where a judge loop beat a single pass

- Charts: MatPlotAgent (2024-02), removing visual feedback dropped GPT-4 from 61.16 to 53.44; PlotGen (2025-02), removing the visual feedback agent cost 10-15%; METAL (2025-02), a separate visual critic added more than 11.33%. https://arxiv.org/abs/2402.11453 , https://arxiv.org/pdf/2502.00988 , https://arxiv.org/pdf/2502.17651v1
- 3D/CAD: CADCodeVerify (ICLR 2025), a VLM answers check questions about the render; point-cloud distance down 7.30%, compile rate up 5.5%. https://arxiv.org/html/2410.05340v2
- Animation (Manim): Code2Video (2025-10), a critic on rendered output, 40% gain over direct generation; Manimator (2026-01) reviews frames for overlap, unreadable text, cut-off content. https://arxiv.org/pdf/2510.01174 , https://arxiv.org/pdf/2601.13453
- Game building: SWE-Game (2026-09, 247 Godot tasks), best Brief-to-Game score 50.38/100; rubric-based visual scores of gameplay clips reach Spearman 0.829 with human ratings. https://arxiv.org/abs/2609.33678
- Translation: TEaR raised COMET-22 from 83.29 to 84.22; a 2026 ACL paper found gains "primarily from fluency, style, and terminology" (excerpt only). https://arxiv.org/html/2402.16379v3
- Prompt optimization: GEPA (2025-07), a reflective loop with a fixed metric, beats MIPROv2 by more than 10 points. https://arxiv.org/abs/2507.19457
- Frontend/UI: Anthropic's best practices, "take a screenshot of the result and compare it to the original. list differences and fix them"; "Two or three rounds is normal" (search excerpts). https://code.claude.com/docs/en/best-practices
- SVG/vector art: mixed. IntroSVG (CVPR 2026) reports state of the art with generate-review-refine; Render-in-the-Loop (2026-04) says "naive visual feedback is ineffective" for base models; a 2026-08 study found VLMs "often failed to notice or fix their own geometric and structural mistakes". https://arxiv.org/html/2604.20730 , https://arxiv.org/pdf/2608.28678
- Unverified: OPRO numbers, slide generation, music loops (searches returned no loop gain).

## Where it did not help

- Tasks the model does reliably alone: "unnecessary overhead" (Anthropic harness post).
- Reasoning and factual QA: "LLMs cannot improve their reasoning performance through intrinsic self-correction" (Huang et al., 2023, https://arxiv.org/pdf/2310.01798); works only "where reliable external feedback is available".
- Where tests exist: in SWE-Game executable checks scored 92.59% balanced accuracy on game behaviour against 78.41% for a video VLM judge.
- Where the judge cannot see the fault (SVG geometry).
- Translation adequacy barely moved.

## Decision rules quoted

- Anthropic: "particularly effective when we have clear evaluation criteria, and when iterative refinement provides measurable value"; the two signs are that human feedback demonstrably improves the output and "the LLM can provide such feedback".
- Hamel Husain: "Use code-based evals for deterministic failures, and an LLM-as-judge for subjective cases"; validate the judge against human labels. https://hamel.dev/blog/posts/evals-faq/evals-faq.pdf
- Community guides: "If you cannot judge quality well, do not build this loop"; "for code, running tests is more reliable than LLM-as-judge scoring".

## Signs during a build

The output is judged correctly only after rendering; without a check Claude "tends to stop once the work merely looks done"; builders grade their own work too high; repeated rejections where the person names a quality (look, feel, fluency) and not a failing behaviour. No source gives a rejection-count threshold (the researcher's inference).

## Autoresearch (Karpathy, 2026-03-07)

Keeps a commit only if the fixed number (val_bpb) improves, else `git reset`; memory is `results.tsv`. Applied since to prompts (accuracy on 30 examples), agents (pass rate on a golden set), render time, latency, test coverage, bundle size. "a loop with no trustworthy metric chases noise". https://deepwiki.com/karpathy/autoresearch/4.3-decision-making-and-branch-management , https://dev.to/dannwaneri/the-fixed-metric-25im

## A. Task kinds that fit, most evidence first

1. Charts and data visuals: workout-visualizer charts; judge sees PNGs against target charts.
2. UI/frontend: open-picture-editor or slideshow-maker screens; screenshots against mockups.
3. Animation: simulator motion, slideshow transitions; frame strips against reference clips.
4. 3D/CAD: Godot scenes; renders from several angles.
5. Prompt and agent files with a metric: report-writer and run-agent prompt files; scored outputs on a fixed set, past rejected outputs as negatives.
6. Drawn art, ASCII/SVG: terminal-pet sprites; a screenshot of the terminal against reference art (SVG evidence mixed).
7. Game presentation and feel: simulator or Godot polish; clip frames plus logs (behaviour belongs to tests).
8. Writing and translation: reports, wiki prose; fluency gains only.
Weakest: music and audio.

Researcher's recommendation: offer the loop for 1-4 and 6 by default; for 5 and numeric tools (build finders, deck optimizers, extraction accuracy) use keep-or-reset on a fixed number in place of a judge.

## B. A rule the planner can apply from a plan's text

Call for the loop when all three hold:
1. The acceptance criterion is judged by looking, listening or reading (look, layout, art, animation, feel, tone) and no executable test or fixed number can decide it.
2. A model judge can perceive the output directly or after a conversion (C).
3. References or rejected examples exist, or the person has already rejected a result the model called fine.

If a fixed number exists, use keep-or-reset on that number. Sources support (1) and (2) best; (3) is the researcher's inference. False alarms: tasks within solo ability (about 20x cost); visual words in a plan whose real failure is behavioural; prose where the loop only polishes style; geometry the judge cannot see; criteria too vague to judge.

## C. What a judge can perceive today

- Still images: yes (Claude: up to 600 per request; 3,000 px or less each above 20). https://platform.claude.com/docs/en/build-with-claude/vision
- Terminal/ASCII art: judge a screenshot, not the text.
- Video and animation: Claude's vision docs cover images only (that Claude takes no video is an inference from that silence); render frame strips or contact sheets at fixed times, and check timing in logs.
- Game feel: turn it into numbers (input-to-response ms, easing curves plotted) plus frames.
- Audio and music: unproven; no source on spectrogram judging.
