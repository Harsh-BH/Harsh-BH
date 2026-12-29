<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Harsh-BH/Harsh-BH/output/hero-dark.svg">
  <img width="100%" alt="A terminal running neofetch for Harsh Bhatt: Arch Linux, IIT Kharagpur class of 2027. The same details are in the text below." src="https://raw.githubusercontent.com/Harsh-BH/Harsh-BH/output/hero-light.svg">
</picture>

I'm Harsh. I build backend and ML systems, and I measure them before I trust them.

- **Now:** founding software engineer at Corra Club, a loyalty platform with 34K members. I own the Shopify integration and the gift-card storefront, and work across the NestJS backend and AWS.
- **Next:** joining Capital One as an associate software engineer.
- **Before:** AI engineer intern at AWL in Sapporo, Japan.
- **Studying:** B.Tech at IIT Kharagpur, class of 2027, with a minor in AI.

[Portfolio](https://portfolio-rust-ten-23.vercel.app) · [LinkedIn](https://www.linkedin.com/in/harsh-bhatt-114a2a293/) · [Kaggle](https://www.kaggle.com/iharshbhatt) · [Medium](https://medium.com/@harsh.aby.007) · [Email](mailto:harsh.aby.007@gmail.com)

## Things I've built

| Project | What it does | Worth a look for |
| --- | --- | --- |
| **[Sentinel](https://github.com/Harsh-BH/Sentinel)**<br>Go | Runs untrusted Python and C++ in nsjail sandboxes, queued through RabbitMQ | A small Python program takes a median of 25.7 ms, sandbox setup included |
| **[garbage-collector](https://github.com/Harsh-BH/garbage-collector)**<br>C++20 | A GC runtime with five collector policies behind one heap | Generational, incremental and concurrent collectors, with the concurrent one clean under ThreadSanitizer |
| **[headroom](https://github.com/Harsh-BH/headroom)**<br>PyTorch | Trains four attention variants from scratch, then serves each one until a 6 GB GPU runs out of memory | Sliding-window attention held 512 sequences in 3,145 MiB, against 4,103 for GQA |
| **[crucible](https://github.com/Harsh-BH/crucible)**<br>Python | An RL environment for training models to write infrastructure code | Rewards come from building and smoke-testing the output, and it studies how a model games the grader |
| **[Memora](https://github.com/Harsh-BH/Memora)**<br>Go | A long-term memory service for LLM agents | I pre-registered a hypothesis about forgetting, and my own experiment falsified it on all five clauses |
| **[claude-voice](https://github.com/Harsh-BH/claude-voice)**<br>Python | Talk to Claude Code on Linux like a phone call | You can interrupt it mid-sentence, and it goes quiet within about 0.4 s |
| **[cirun](https://github.com/Harsh-BH/cirun)**<br>C++23 | A local CI runner for YAML pipelines | Runs each stage's jobs in parallel, and can block a `git push` that would fail |
| **[aula-f75-linux](https://github.com/Harsh-BH/aula-f75-linux)**<br>Python | Controls my keyboard's lighting and its tiny screen from Linux | The protocol was recovered from the vendor's Windows driver and checked against USB captures |

## My contribution graph, garbage-collected

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Harsh-BH/Harsh-BH/output/heap-dark.svg">
  <img width="100%" alt="My contribution graph drawn as a heap: days with contributions are marked, empty days are swept away, and the survivors are compacted to the left." src="https://raw.githubusercontent.com/Harsh-BH/Harsh-BH/output/heap-light.svg">
</picture>

Days with contributions are live objects and empty days are garbage. It marks, sweeps and compacts, like one of the collectors in [garbage-collector](https://github.com/Harsh-BH/garbage-collector).

## Competitions

- **Gold**, Inter IIT Tech Meet 13.0, on the Dream11 team problem
- **Finalist**, Amex Campus Challenge 2026
- **Amazon ML Summer School 2026**, one of 3,000 selected from 134,421 applicants
- **Codeforces Expert**, peak rating 1606 ([harsh21112005](https://codeforces.com/profile/harsh21112005))

<sub>Both graphics are drawn daily by [render.py](render.py), using only the Python standard library.</sub>
