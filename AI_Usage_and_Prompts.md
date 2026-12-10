# AI Usage and Prompts

**Course** — AIAA3201 Introduction to Computer Vision

**Project** — Static and Video Depth Estimation with Flow-Guided Same-Layer Sampling

## Use of AI

- **OpenAI ChatGPT** helped read course materials, review the report and code repository against the requirements, summarize submission gaps, and draft an AI-use disclosure.
- **OpenAI Codex** helped plan the project, implement and debug the course video baselines and temporal refinement, prepare CUDA runs, inspect Sintel evaluation and alternative scorers, and organize figures, documentation, submission files, and the repository. Code and analysis proposed by Codex were checked against saved outputs, source code, or project records where available.

This disclosure documents the submitting student's recovered records and the supplied ChatGPT disclosure draft. The public prompt list preserves selected original wording. The longer local conversation record includes routine follow-ups and excluded private context. Use by the other team member, conversations from other accounts or tools, and how the final report's Figure 1 was produced could not be verified from these records.

## Prompt list

### ChatGPT

| ID | Original prompt supplied in the disclosure draft |
| --- | --- |
| G01 | 阅读课程有关邮件 听我指挥 |
| G02 | 这是我们现有的文章和仓库 你看看是否符合要求 |
| G03 | 把缺少的东西和我说一下，写成markdown |
| G04 | AI使用单独写一个markdown吧 |

### Codex

| ID | Activity | Original prompt |
| --- | --- | --- |
| C01 | Course requirements | 阅读要求和项目 我们都需要做什么 part1 2 3 |
| C02 | Coordination | 在我们正式开始写代码前 两个人需要统一什么标准？ |
| C03 | Frame count | 为什么要100帧？70帧不行吗 |
| C04 | Baseline experiments | 从cuda里也看看 主要是看part1和part2的任务都完成没 |
| C05 | Presentation | 那你现在可以告诉我 按照这个课程的video要求 你觉得我们的PPT可以讲些什么呢？4分钟以内 |
| C06 | Presentation | 再给我详细讲一下B在part2做的内容 |
| C07 | Part 3 | 然后给我看看还有什么新的改进方向还是现在的sota已经很好了？ |
| C08 | Part 3 literature | 给我在google scale上面找相关文献 然后形成一个survey 写一个markdown出来 然后reference都列出来 |
| C09 | Sintel evaluation | 那我们可以用自己的评分器用他的方法和我们自己的方法进行对比吗？或者有没有什么别的评分器啊 |
| C10 | Scorer verification | 一个是我们之前写的那个，一个是这个新的，你两个都跑一下。然后我还很困惑，为什么同样的评分器在不同人的环境下就不一样 |
| C11 | Repository organization | 嗯嗯 你给我把代码仓库整理一下 可以整理成那种src放代码，docs放解释什么什么的那种吗 |
| C12 | Course material review | 阅读一下这个然后听我指挥 |

## AI tool citations

- OpenAI. *ChatGPT* [Generative AI assistant]. [Product](https://chatgpt.com/).
- OpenAI. *Codex* [AI coding agent]. [Product](https://openai.com/codex/).
