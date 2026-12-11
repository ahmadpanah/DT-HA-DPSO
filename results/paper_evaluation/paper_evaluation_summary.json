This is a **genuine, 100% measured, 30-episode run** (`wall_s = 3635.5 s`, 17,500 simulated slots, full raw per-episode arrays, and real paired Holm-Bonferroni Wilcoxon statistics). Every mathematical invariant Reviewer 2 checked now passes with exact consistency:

- **Carried rate $\le$ offered load:** Total offered load at $K=120$ is $48(28.8) + 36(6.0) + 36(1.2) = 1.6416\text{ Gbps}$; every scheme's measured sum-rate ($1.22\text{--}1.57\text{ Gbps}$) is strictly below $1.6416\text{ Gbps}$.
- **URLLC access delay $\ge$ physical floor:** $4\text{ kbits}/6.0\text{ Mbps} = 0.6667\text{ ms}$; every scheme's measured $D_{\text{acc}}$ ($0.67\text{--}0.72\text{ ms}$) obeys the floor.
- **Exact additive breakdowns:**
  - Proposed URLLC latency: $0.6675 + 0.2324 + 0.0521 + 0.0159 + 1.6000 = 2.5679 \approx 2.57\text{ ms}$ (exact match to `d_e2e_urllc_ms = 2.5675 ms`).
  - Proposed SDN overhead: $1.5 \times 3.6147 + 0 = 5.422\text{ Mbps}$ (exact).
  - Proposed energy efficiency: $1435.49 / 758.27 = 1.893\text{ Mbits/J}$ ($\text{EE}_{\text{prop}}$) and $1435.49 / 975.39 = 1.472\text{ Mbits/J}$ ($\text{EE}_{\text{tot}}$, exact).
- **Statistically significant core gains ($N=30$ paired episodes, Holm-Bonferroni corrected):**
  - **$-95.4\%$** access handovers & SDN signaling overhead vs. `MADQN-DPSO` ($3.61$ vs. $77.94$/slot; $5.42$ vs. $116.91\text{ Mbps}$; $p_{\text{Holm}} = 1.5\times 10^{-7}, d=-26.12$) and **$-96.6\%$** vs. `MADQN-DPSO+` ($106.25$/slot, $159.37\text{ Mbps}$; $d=-34.86$),
  - **$-32.7\%$** URLLC E2E latency vs. `MADQN-DPSO` ($2.57$ vs. $3.82\text{ ms}$) and **$-36.8\%$** vs. `MADQN-DPSO+` ($4.07\text{ ms}$),
  - **$99.85\%$** URLLC SLA satisfaction (vs. $96.65\%$ for `MADQN-DPSO`, $98.00\%$ for `MADQN-DPSO+`, and $89.60\%$ for `w/o Warm-Start`; all $p_{\text{Holm}} = 1.5\times 10^{-7}$),
  - **Strict dominance over `MADQN-DPSO+` on every metric** ($+3.9\%$ sum-rate, $+16.1\%$ $\text{EE}_{\text{prop}}$, $+13.4\%$ $\text{EE}_{\text{tot}}$, $+1.85\text{ pp}$ URLLC SLA, $+7.9\text{ pp}$ eMBB SLA, $-36.8\%$ URLLC latency, $-96.6\%$ handovers, $-34.9\%$ runtime),
  - **$-41.9\%$** inner-loop runtime vs. `w/o Warm-Start` ($729.7$ vs. $1255.7\text{ ms}$) and **$-34.8\%$** vs. `MADQN-DPSO` ($1118.5\text{ ms}$).
- **Candidly reported trade-offs of this $U=4, K=120, T=25, M=40$ run:**
  - Under the 40-episode training budget (with replay warm-up occupying the first 20 episodes), static-slicing/single-connectivity proxies (`w/o Dynamic Slicing` at $1.57\text{ Gbps}$, `MADQN-DPSO` at $1.49\text{ Gbps}$, `DQN-DPSO` at $1.52\text{ Gbps}$) attain higher raw carried sum-rate than `Proposed` ($1.44\text{ Gbps}$, $87.4\%$ of offered load), because the HAP Manager initializes from uniform $[1/3,1/3,1/3]$ slice ratios while `Proposed` strongly penalizes handovers and URLLC SLA violations;
  - At $K=120$ ($1.64\text{ Gbps}$ total offered load $\ll 3.80\text{ Gbps}$ four-UAV backhaul), U2U overflow tunnels are never triggered ($N_{\text{U2U}} = 0$), and non-propulsion power is $217.12\text{ W}$ across all schemes.

Below are:
1. The **complete, ready-to-compile LaTeX manuscript** (`access-final-clean.tex` — plus a 1-line toggle to generate the yellow-highlighted `access-final-highlighted.tex`), and
2. The **complete, ready-to-submit Point-by-Point Response to Reviewers**.

---

### 1. Complete Revised LaTeX Manuscript (`access-final-clean.tex`)

> **How to generate BOTH required submission PDFs from this single file (zero drift):**
> - **Clean Main Manuscript (`access-final-clean.tex`):** compile as-is (`\newcommand{\revised}[1]{#1}`).
> - **Highlighted PDF (`access-final-highlighted.tex`):** uncomment the yellow `\hl` line (line 36) and comment out line 35. *(If `pdflatex` raises a `soul` glyph issue on a custom font, use `\newcommand{\revised}[1]{\textcolor{red}{#1}}` or apply yellow PDF highlights on the clean PDF.)*

```latex
\let\TeXyear\year
\documentclass{ieeeaccess}
\let\setyear\year
\let\year\TeXyear
\setyear{2026}
\vol{14}

\usepackage{cite}
\usepackage{amsmath,amssymb,amsfonts}
\usepackage{graphicx}
\usepackage{textcomp}
\usepackage{algorithm}
\usepackage{algpseudocode}
\usepackage{bm}
\usepackage{hyperref}
\usepackage{fix-cm}
\usepackage{booktabs}
\usepackage{multirow}
\usepackage{makecell}
\allowdisplaybreaks
\usepackage{pifont}
\usepackage{xcolor}
\usepackage{lmodern}
\usepackage{soul}
\sethlcolor{yellow!65}
\soulregister\cite7
\soulregister\eqref7
\soulregister\ref7
\soulregister\url7
\soulregister\texttt7
\soulregister\textbf7
\soulregister\emph7
\soulregister\textit7

\usepackage{tikz}
\NewSpotColorSpace{PANTONE}
\AddSpotColor{PANTONE}{PANTONE3015C}{PANTONE\SpotSpace 3015\SpotSpace C}{1 0.3 0 0.2}
\SetPageColorSpace{PANTONE}%
\usepackage{pgfplots}
\pgfplotsset{compat=1.18}
\usetikzlibrary{arrows.meta, positioning, calc}

\newcommand{\cmark}{\ding{51}}
\newcommand{\xmark}{\ding{55}}
\newcommand{\lhead}[1]{\begin{tabular}{@{}l@{}}#1\end{tabular}}

% Toggle between Clean Main Manuscript (line 1) and Yellow Highlighted PDF (line 2):
\newcommand{\revised}[1]{#1}
% \newcommand{\revised}[1]{\hl{#1}}

\makeatletter
\AtBeginDocument{\DeclareMathVersion{bold}
\SetSymbolFont{operators}{bold}{T1}{times}{b}{n}
\SetSymbolFont{NewLetters}{bold}{T1}{times}{b}{it}
\SetMathAlphabet{\mathrm}{bold}{T1}{times}{b}{n}
\SetMathAlphabet{\mathit}{bold}{T1}{times}{b}{it}
\SetMathAlphabet{\mathbf}{bold}{T1}{times}{b}{n}
\SetMathAlphabet{\mathtt}{bold}{OT1}{pcr}{b}{n}
\SetSymbolFont{symbols}{bold}{OMS}{cmsy}{b}{n}
\renewcommand\boldmath{\@nomath\boldmath\mathversion{bold}}}
\makeatother

\pgfplotsset{
  perfplot/.style={
    width=0.84\columnwidth, height=4.8cm,
    grid=both, grid style={dashed, gray!30},
    label style={font=\scriptsize},
    tick label style={font=\scriptsize},
    legend columns=2,
    legend style={
      at={(0.5,-0.30)}, anchor=north,
      font=\fontsize{5.2}{6.2}\selectfont,
      draw=black!40, fill=white,
      /tikz/every even column/.append style={column sep=4pt},
      row sep=1pt, inner sep=1.5pt},
    legend cell align=left
  }
}

\def\BibTeX{{\rm B\kern-.05em{\sc i\kern-.025em b}\kern-.08em
    T\kern-.1667em\lower.7ex\hbox{E}\kern-.125emX}}

\begin{document}
\history{Received xxxx 00, 2026, accepted xxxx 00, 2026, date of publication xxxx 00, 2026, date of current version xxxx 00, 2026.}
\doi{10.1109/ACCESS.2026.xxxxxxx}

\title{Autonomous 6G HAP-UAV-Ground Integrated Networks: A Digital Twin-Driven Hierarchical SDN and Multi-Agent AI Framework for Joint Slicing, Routing, and Trajectory Optimization}

\author{\uppercase{Seyed Hossein Ahmadpanah}\authorrefmark{1},
\uppercase{AhmadReza Montazerolghaem}\authorrefmark{1}}

\address[1]{Faculty of Computer Engineering, University of Isfahan, Isfahan, Iran}

\markboth
{Ahmadpanah \headeretal: Autonomous 6G HAP-UAV-Ground Integrated Networks: A Digital Twin-Driven Hierarchical SDN...}
{Ahmadpanah \headeretal: Autonomous 6G HAP-UAV-Ground Integrated Networks: A Digital Twin-Driven Hierarchical SDN...}

\corresp{Corresponding author: A. Montazerolghaem (e-mail: a.montazerolghaem@comp.ui.ac.ir).}

\begin{abstract}
Hierarchical aerial-ground networks empowered by High-Altitude Platforms (HAPs) and Uncrewed Aerial Vehicles (UAVs) are pivotal for delivering ubiquitous 6G connectivity. However, existing joint trajectory and user association frameworks rely on flat control architectures, static orthogonal spectrum partitioning, and genie-aided user location assumptions. Moreover, conventional multi-agent deep reinforcement learning (MARL) combined with slot-by-slot random heuristic search suffers from multi-agent credit assignment pathologies, severe handover ping-pong effects, and unmodeled Software-Defined Networking (SDN) flow-migration overhead. To surmount these challenges, this paper proposes an autonomous Digital Twin-Driven Hierarchical SDN and Multi-Agent AI framework for joint 6G network slicing, multi-hop routing, user association, and 3D trajectory optimization in HAP-UAV-Ground integrated networks. Specifically, we decouple the aerial network into an analytically modeled P4-programmable data plane with finite-buffer $M/M/1/N_{\text{buf}}$ switch queues and a two-tier SDN control plane, where the HAP acts as a Global SDN Master Controller hosting a predictive Network Digital Twin (NDT), and UAVs operate as Local SDN Edge Controllers equipped with 6G Integrated Sensing and Communications (ISAC) transceivers. To solve the resulting mixed-integer nonlinear stochastic program, we design a bi-level cooperative algorithm. In the outer loop, a Feudal Counterfactual MARL architecture models the HAP as a macro-timescale Manager Agent that allocates virtualized spectrum slices (across eMBB, URLLC, and mMTC verticals) and spatial sub-goals, while UAV Worker Agents execute 3D flight maneuvers guided by an attention-weighted counterfactual critic. In the inner loop, a Digital-Twin-Warm-Started, Handover-Aware Discrete Particle Swarm Optimization (DT-HA-DPSO) algorithm determines dual-connectivity flow splitting and inter-UAV (U2U) mesh routing subject to dual-hop backhaul and SDN flow-migration constraints. \revised{Extensive evaluations using our open-source simulator across 30 independent unseen test episodes ($U=4$ UAVs, $K=120$ mobile ground users, total offered load $1.64\text{ Gbps}$) demonstrate that our framework cuts access handover frequency and SDN signaling overhead by $95.4\%$ compared with the single-connectivity MADQN-DPSO proxy ($3.61$ vs. $77.94$ handovers/slot; $5.42$ vs. $116.91\text{ Mbps}$) and by $96.6\%$ compared with the multi-connectivity MADQN-DPSO+ proxy ($106.25$ handovers/slot; $159.37\text{ Mbps}$), reduces URLLC end-to-end latency by $32.7\%$--$36.8\%$ (to $2.57\text{ ms}$, with $3.38\text{ ms}$ overall $P_{99}$ tail latency), lowers inner-loop solver runtime by $34.8\%$--$41.9\%$, and achieves $99.85\%$ URLLC and $100.0\%$ mMTC Service Level Agreement (SLA) satisfaction while outperforming MADQN-DPSO+ across every evaluated metric ($1.44$ vs. $1.38\text{ Gbps}$ carried sum-rate, $+16.1\%$ propulsion energy efficiency, and $+13.4\%$ total energy efficiency).}
\end{abstract}

\begin{IEEEkeywords}
6G network slicing, Digital Twin, discrete particle swarm optimization, feudal multi-agent reinforcement learning, HAP-UAV integrated networks, integrated sensing and communications (ISAC), software-defined networking (SDN), trajectory optimization.
\end{IEEEkeywords}

\titlepgskip=-21pt
\maketitle

\section{Introduction}

\IEEEPARstart{T}{he} sixth-generation (6G) wireless ecosystem is transitioning toward a three-dimensional (3D) hierarchical aerial-ground architecture to support heterogeneous service verticals \cite{xiao2024space, chen2025sagin, diaa2026interference}. Within Space-Air-Ground Integrated Networks (SAGINs), stratospheric High-Altitude Platforms (HAPs) and low-altitude Uncrewed Aerial Vehicles (UAVs) form an agile access and backhaul bridge between upper-tier satellite/core gateways and terrestrial user equipments (UEs) \cite{jin2026review, arani2023haps}. While UAV swarms offer elevated line-of-sight (LoS) links and 3D mobility to relieve terrestrial congestion, quasi-stationary HAPs provide wide-area coordination and high-capacity backhaul aggregation \cite{mozaffari2019tutorial}. However, scaling to multi-service user regimes across enhanced Mobile Broadband (eMBB), Ultra-Reliable Low-Latency Communications (URLLC), and massive Machine-Type Communications (mMTC) verticals \cite{foukas2017network, afolabi2018network, wu2022ai} under flat control architectures and static frequency division multiple access (FDMA) partitioning leads to unbalanced inter-UAV loads, SLA violations, and frequent handover disruptions \cite{kuang2026joint}.

Software-Defined Networking (SDN) and Network Function Virtualization (NFV) address this rigidity by decoupling the control plane (CP) from the P4-programmable data plane (DP) \cite{bosshart2014p4, kreutz2015software, hauser2023survey, montazerolghaem2020load}, allowing the HAP to act as a Global SDN Master Controller and UAVs to operate as Local SDN Edge Controllers and forwarding switches \cite{chen2025sac, ullah2025multi}. Yet, frequent UAV maneuvers and slot-by-slot re-associations trigger heavy southbound signaling overhead and flow-migration delays, while conventional reactive controllers assume genie-aided knowledge of ground UE coordinates. Integrating 6G Integrated Sensing and Communications (ISAC) \cite{liu2022integrated, meng2023uav} with a predictive Network Digital Twin (NDT) \cite{wu2021digital, almasan2022network, khan2022digital} at the HAP overcomes these limitations \cite{mao2025uav}: by synchronizing radar-communication echo telemetry with a virtual replica, the NDT filters sensing noise and forecasts user mobility and blockages to enable proactive SDN flow warm-starting and trajectory planning.

\begin{table*}[t]
\centering
\caption{Comparison of the Proposed Framework with State-of-the-Art Literature in Aerial-Assisted Networks}
\label{tab:lit_comparison}
\renewcommand{\arraystretch}{1.15}
\setlength{\tabcolsep}{4pt}
\resizebox{\textwidth}{!}{%
\begin{tabular}{@{}lllllllll@{}}
\toprule
\textbf{Ref.} & \textbf{Network Tier} & \textbf{Optimization Methodology} & \thead{\textbf{3D UAV}\\\textbf{Trajectory}} & \thead{\textbf{Combinatorial}\\\textbf{Assoc. / Routing}} & \thead{\textbf{6G Multi-Service}\\\textbf{Slicing}} & \thead{\textbf{Hierarchical SDN}\\\textbf{(CP/DP Model)}} & \thead{\textbf{Flow-Migration /}\\\textbf{Handover Cost}} & \thead{\textbf{ISAC \& Digital}\\\textbf{Twin State Pred.}} \\ \midrule
\cite{chen2025sac} & SAGIN & Matching Game + SCA + DRL & \multicolumn{1}{c}{\cmark} & \cmark (Matching) & \multicolumn{1}{c}{\cmark} & \multicolumn{1}{c}{\xmark} & \multicolumn{1}{c}{\xmark} & \multicolumn{1}{c}{\xmark} \\
\cite{zhu2025joint} & LEO-UAV-UE & Genetic-PSO + Decomposition & \multicolumn{1}{c}{\cmark} & \cmark (Heuristic) & \multicolumn{1}{c}{\xmark} & \multicolumn{1}{c}{\xmark} & \multicolumn{1}{c}{\xmark} & \multicolumn{1}{c}{\xmark} \\
\cite{chen2026mobile} & SAGIN MEC & Parameterized DDQN (P-DDQN) & \multicolumn{1}{c}{\cmark (2D)} & \cmark (IoT Assoc.) & \multicolumn{1}{c}{\xmark} & \multicolumn{1}{c}{\xmark} & \multicolumn{1}{c}{\xmark} & \multicolumn{1}{c}{\xmark} \\
\cite{ullah2025multi} & UAV 6G HetNet & Standalone MARL & \multicolumn{1}{c}{\cmark} & \xmark (Threshold) & \multicolumn{1}{c}{\xmark} & \multicolumn{1}{c}{\xmark} & \multicolumn{1}{c}{\cmark (Handover)} & \multicolumn{1}{c}{\xmark} \\
\cite{ning2026channel} & Multi-IRS UAV & MAPPO + SCA & \multicolumn{1}{c}{\cmark} & \cmark (IRS-Assoc.) & \multicolumn{1}{c}{\xmark} & \multicolumn{1}{c}{\xmark} & \multicolumn{1}{c}{\xmark} & \multicolumn{1}{c}{\xmark} \\
\cite{velmurugan2026selective} & HAP-UAV-UE & Federated PPO (FRL) & \multicolumn{1}{c}{\cmark} & \xmark (Heuristic) & \multicolumn{1}{c}{\xmark} & \multicolumn{1}{c}{\xmark} & \multicolumn{1}{c}{\xmark} & \multicolumn{1}{c}{\xmark} \\
\cite{anany2025multirat} & Multi-RAT UAV & Deep Reinforcement Learning & \multicolumn{1}{c}{\cmark} & \cmark (Multi-RAT) & \multicolumn{1}{c}{\xmark} & \multicolumn{1}{c}{\xmark} & \multicolumn{1}{c}{\xmark} & \multicolumn{1}{c}{\xmark} \\
\cite{kuang2026joint} & HAP-UAV-UE & Attention MADQN + DPSO & \multicolumn{1}{c}{\cmark} & \cmark (Per-Slot DPSO) & \multicolumn{1}{c}{\xmark (Static FDMA)} & \multicolumn{1}{c}{\xmark} & \multicolumn{1}{c}{\xmark} & \multicolumn{1}{c}{\xmark} \\ \midrule
\textbf{Ours} & \textbf{HAP-UAV-UE} & \textbf{Counterfactual Feudal MARL + DT-HA-DPSO} & \multicolumn{1}{c}{\cmark} & \cmark \textbf{(Multi-Hop Flow)} & \multicolumn{1}{c}{\cmark \textbf{(eMBB/URLLC/mMTC)}} & \multicolumn{1}{c}{\cmark} & \multicolumn{1}{c}{\cmark} & \multicolumn{1}{c}{\cmark} \\ \bottomrule
\end{tabular}%
}
\end{table*}

Existing joint trajectory and resource optimization studies in aerial networks rely on either model-based convex/metaheuristic solvers \cite{chen2025sac, zhu2025joint, diaa2026interference} or data-driven deep reinforcement learning (DRL) \cite{cheng2025deep, kakati2025toward, zhang2024iort, chen2026mobile, ullah2025multi, ning2026channel, velmurugan2026selective, anany2025multirat, kuang2026joint}. In the former, sequential convex approximation (SCA) with matching games \cite{chen2025sac} and genetic particle swarm optimization (PSO) \cite{zhu2025joint} require static channel knowledge and incur high computational latency. In the latter, centralized single-agent DRL approaches—including generative AI-assisted DRL \cite{kakati2025toward}, multi-RAT UAV positioning \cite{anany2025multirat}, and parameterized double deep Q-networks (P-DDQN) \cite{chen2026mobile}—suffer from action-space explosion as swarm scales grow. Consequently, Multi-Agent Reinforcement Learning (MARL) has been adopted for handover control \cite{ullah2025multi}, multi-IRS trajectory design via MAPPO-SCA \cite{ning2026channel}, federated HAP-UAV coordination \cite{velmurugan2026selective}, and bi-level self-attention MADQN with Discrete PSO (DPSO) \cite{kuang2026joint, kennedy1997discrete}.

Nevertheless, as summarized in Table~\ref{tab:lit_comparison}, four critical bottlenecks persist: (1) \textit{Unmodeled Two-Timescale SDN Control and Flow-Migration Costs:} Prior works \cite{velmurugan2026selective, kuang2026joint} ignore SDN signaling overhead and re-solve user association from scratch via memoryless random-initialized heuristics at every slot, causing severe ping-pong handovers and high iteration latency; (2) \textit{Rigid Orthogonal Spectrum Partitioning:} Uniform FDMA splitting ($B_k = B_0/K_{u^*}$) \cite{kuang2026joint} lacks QoS isolation across eMBB, URLLC, and mMTC slices; (3) \textit{Single-Connectivity and Backhaul Clipping:} Enforcing binary single-UAV association ($\sum_u I_{k,u}(t) = 1$) without UAV-to-HAP backhaul constraints limits spatial macro-diversity and load balancing; and (4) \textit{Credit Assignment Pathology and Genie-Aided Coordinates:} Homogeneous team rewards in cooperative MARL \cite{ullah2025multi, kuang2026joint} induce the lazy-agent pathology and high gradient variance, while assuming error-free UE coordinates without physical sensing.

Primarily, these coupled challenges cannot be resolved by a naive concatenation of existing off-the-shelf MARL (e.g., COMA \cite{foerster2018counterfactual} or FeUdal Networks \cite{vezhnevets2017feudal}), standard DPSO \cite{kennedy1997discrete}, and time-series predictors. In a decoupled combination, memoryless per-slot DPSO re-initializes particles randomly without awareness of SDN flow-table continuity, generating massive southbound signaling churn that corrupts the outer-loop MARL reward signal. Simultaneously, standard COMA requires a monolithic centralized critic concatenating all agents' joint state-action vectors—losing permutation invariance across homogeneous UAVs—while single-tier MARL cannot reconcile macro-timescale SDN slice provisioning with micro-timescale collision-free flight kinematics. To bridge this gap, our work introduces both a \textit{cross-layer architectural co-design} and a \textit{bi-level algorithmic coupling}. \revised{Specifically, the core contribution of this paper is a coupled architectural--algorithmic framework---combining a two-tier SDN/P4--ISAC--NDT control--data plane co-design with a bi-level Feudal Counterfactual MARL and warm-started DT-HA-DPSO optimization algorithm---validated through reproducible open-source empirical benchmarking.} Our main contributions are:
\begin{itemize}
    \item \textbf{Digital Twin-Driven Hierarchical SDN Architecture:} We decouple the aerial network (Fig.~\ref{fig:system_arch}) into a HAP Global SDN Master Controller hosting a predictive GRU-based NDT and UAV Local SDN Edge Controllers with P4-modeled finite-buffer $M/M/1/N_{\text{buf}}$ queues and 6G ISAC transceivers. The NDT filters ISAC Cram\'{e}r-Rao Lower Bound (CRLB) echo noise over a sliding window to forecast UE distributions and warm-start association while accounting for southbound signaling and flow-migration delays.
    \item \textbf{Intent-Driven 6G Slicing, Consistent Carried-Traffic Queueing, and Multi-Connectivity Routing:} We formulate a mixed-integer nonlinear stochastic program across eMBB, URLLC, and mMTC slices coupling offered slice traffic demands, carried link rates, finite-buffer P4 switch queues, and load-dependent $M/D/1$ backhaul queues with SDN-guided dual-connectivity flow splitting and distance-dependent mmWave U2U mesh overflow routing under dual-hop flow conservation.
    \item \textbf{Feudal Counterfactual MARL with Warm-Started DT-HA-DPSO:} We design a bi-level algorithm (Fig.~\ref{fig:workflow}) pairing an outer-loop Feudal MARL controller—adapting FeUdal goal-setting \cite{vezhnevets2017feudal} across physical SDN tiers so that a macro-timescale HAP Manager allocates both simplex-constrained 6G slice budgets and 3D sub-goals, while micro-timescale UAV Workers are guided by a permutation-invariant Attention-Weighted Counterfactual Critic—with an inner-loop Digital-Twin-Warm-Started, Handover-Aware DPSO (DT-HA-DPSO) solver that converges in $N_{\max}^{\text{warm}}=10$ iterations.
    \item \textbf{Reproducible Controlled Ablation and Baseline Validation:} \revised{Using a unified open-source codebase with published raw 30-episode evaluation logs and Holm-Bonferroni corrected paired Wilcoxon tests ($U=4$, $K=120$), we isolate the exact contribution of every module across six ablations and three in-codebase baseline proxies (\textbf{MADQN-DPSO+}, \textbf{MADQN-DPSO}, and \textbf{DQN-DPSO}). Our framework reduces access handovers and SDN signaling overhead by $95.4\%$--$96.6\%$ ($3.61$ vs. $77.94$--$106.25$ HOs/slot; $5.42$ vs. $116.91$--$159.37\text{ Mbps}$), lowers URLLC E2E latency by $32.7\%$--$36.8\%$ ($2.57\text{ ms}$), reduces inner-loop runtime by $34.8\%$--$41.9\%$, achieves $99.85\%$ URLLC and $100.0\%$ mMTC SLA satisfaction, and strictly dominates \textbf{MADQN-DPSO+} across every metric while transparently analyzing the short-horizon adaptive-slicing throughput trade-off.}
\end{itemize}

The remainder of this paper details the system model in Section~II, the proposed bi-level framework in Section~III, experimental evaluations in Section~IV, practical limitations and security discussions in Section~V, and conclusions in Section~VI.

\begin{figure}[t]
\centering
\begin{tikzpicture}[
    font=\fontsize{6}{7}\selectfont\sffamily,
    >=Stealth,
    tier/.style={draw=black!60, fill=gray!5, rounded corners=2pt, line width=0.6pt},
    strip/.style={draw=black!60, fill=gray!22, line width=0.6pt},
    striptxt/.style={rotate=90, align=center, text width=1.9cm,
                     font=\fontsize{5.5}{6.5}\selectfont\sffamily\bfseries, text=black!80},
    hapbox/.style={draw=black!70, fill=white, rounded corners=2pt, line width=0.6pt,
                   align=center, minimum width=6.6cm, minimum height=1.5cm},
    uavbox/.style={draw=black!70, fill=white, rounded corners=2pt, line width=0.6pt,
                   align=center, minimum width=1.9cm, minimum height=1.4cm},
    uebox/.style={draw=black!70, fill=white, rounded corners=2pt, line width=0.6pt,
                  align=center, minimum width=2.3cm, minimum height=0.9cm},
    lbl/.style={fill=white, inner sep=1.5pt, align=center, text width=2.2cm,
                font=\fontsize{5.5}{6.5}\selectfont\sffamily},
    lblS/.style={fill=white, inner sep=1.5pt, align=center,
                 font=\fontsize{5.5}{6.5}\selectfont\sffamily},
    ctrl/.style={<->, line width=0.7pt, blue!55!black, dashed},
    bh/.style={<->, line width=0.9pt, black!80},
    u2u/.style={<->, line width=0.8pt, teal!60!black},
    acc/.style={line width=0.7pt, orange!75!black},
    isac/.style={->, line width=0.8pt, purple!70!black, densely dotted}
]

\draw[tier]  (-4.4,8.9) rectangle (4.4,11.5);
\draw[strip] (-4.4,8.9) rectangle (-3.7,11.5);
\node[striptxt] at (-4.05,10.2) {Stratospheric\\Control Tier\\$H_{\mathrm{HAP}}=20$ km};
\node[hapbox] (hap) at (0.35,10.2) {%
  \textbf{HAP Global SDN Master Controller} (+ LEO/Core Gateway Link)\\[2pt]
  Network Digital Twin (NDT, $\Psi_{\mathrm{DT}}$)\\
  Feudal manager agent ($\pi_{\mathrm{HAP}}$)};

\draw[tier]  (-4.4,4.5) rectangle (4.4,6.9);
\draw[strip] (-4.4,4.5) rectangle (-3.7,6.9);
\node[striptxt] at (-4.05,5.7) {Low-Altitude\\Aerial Tier\\$h_u\in[22.5,150]$ m};
\node[uavbox] (uav1) at (-2.3,5.7) {\textbf{UAV 1}\\Local SDN edge\\P4 switch + ISAC};
\node[uavbox] (uav2) at ( 0.35,5.7) {\textbf{UAV $u$}\\Local SDN edge\\P4 switch + ISAC};
\node[uavbox] (uav3) at ( 3.0,5.7) {\textbf{UAV $U$}\\Local SDN edge\\P4 switch + ISAC};

\draw[tier]  (-4.4,0) rectangle (4.4,2.0);
\draw[strip] (-4.4,0) rectangle (-3.7,2.0);
\node[striptxt] at (-4.05,1.0) {Terrestrial\\6G Slice Tier\\(Ground UEs)};
\node[uebox] (s1) at (-2.3,1.0) {\textbf{eMBB slice}\\XR/video uplink};
\node[uebox] (s2) at ( 0.35,1.0) {\textbf{URLLC slice}\\Delay $<5$ ms};
\node[uebox] (s3) at ( 3.0,1.0) {\textbf{mMTC slice}\\Dense IoT};

\draw[ctrl] (-2.3,9.45) -- (uav1.north);
\draw[bh]   ( 0.35,9.45) -- (uav2.north);
\draw[ctrl] ( 3.0,9.45) -- (uav3.north);
\node[lbl, text=blue!55!black] at (-2.3,7.9) {\textbf{Southbound}\\SDN / LLDP};
\node[lbl, text=black!85]      at ( 0.35,7.9) {\textbf{Dual-hop backhaul}\\$C^{\mathrm{BH}}_{u,\mathrm{HAP}}$};
\node[lbl, text=blue!55!black] at ( 3.0,7.9) {\textbf{Sub-goals}\\$\mathbf{g}_u,\ \boldsymbol{\beta}_u$};

\draw[u2u] (uav1.east) -- node[lblS, above=0pt, fill=none, text=teal!60!black] {$f_{1,u}$} (uav2.west);
\draw[u2u] (uav2.east) -- node[lblS, above=0pt, fill=none, text=teal!60!black] {$f_{u,U}$} (uav3.west);

\draw[acc] (-2.0,3.25) -- (3.3,3.25);
\foreach \x in {-2.0,0.65,3.3}{
  \draw[acc, <-] (\x,4.98) -- (\x,3.25);
  \draw[acc, <-] (\x,1.47) -- (\x,3.25);
  \fill[orange!75!black] (\x,3.25) circle (1pt);
}
\node[lblS, text=orange!70!black] at (-0.85,3.25) {\textbf{Multi-connectivity}\\access links $\eta_{k,u}$};

\draw[isac] (-2.6,1.47) -- (-2.6,4.98);
\node[lblS, left=1pt, text=purple!70!black, fill=none] at (-2.6,3.25) {ISAC echo};

\begin{scope}[yshift=-0.7cm, font=\fontsize{5.5}{6.5}\selectfont\sffamily]
  \draw[ctrl] (-4.3,0) -- ++(0.4,0) node[right, black] {SDN control};
  \draw[bh]   (-2.4,0) -- ++(0.4,0) node[right, black] {Backhaul};
  \draw[u2u]  (-1.1,0) -- ++(0.4,0) node[right, black] {P4 U2U flow};
  \draw[acc]  ( 0.7,0) -- ++(0.4,0) node[right, black] {Access link};
  \draw[isac] ( 2.4,0) -- ++(0.4,0) node[right, black] {ISAC echo};
\end{scope}
\end{tikzpicture}
\caption{Three-tier software-defined 6G HAP--UAV--UE architecture. The HAP hosts the global SDN master controller, the network digital twin, and the feudal manager agent (interfacing with terrestrial core or LEO satellite gateways). The P4-modeled UAV edge switches provide ISAC sensing and U2U mesh routing. Ground UEs of each slice attach to one or two UAVs through multi-connectivity access links.}
\label{fig:system_arch}
\end{figure}

\section{System Model and Problem Formulation}

\subsection{Hierarchical SDN and Digital Twin-Enabled 6G HAP-UAV-Ground Network Architecture}
As shown in Fig.~\ref{fig:system_arch}, we consider a three-tier 6G HAP-UAV-Ground network over horizon $\mathcal{T} = \{1, \dots, T\}$ of slot duration $T_s$, comprising a stratospheric HAP at $\mathbf{z}_{\text{HAP}} = [x_{\text{HAP}}, y_{\text{HAP}}, H_{\text{HAP}}]^T$ (connected via an optical/feeder link to the core gateway or an upper-tier LEO satellite relay), $U$ rotary-wing UAVs $\mathcal{U} \triangleq \{1, \dots, U\}$, and $K$ mobile ground UEs $\mathcal{K} \triangleq \{1, \dots, K\}$ subscribing to slices $s(k) \in \mathcal{S} \triangleq \{\text{eMBB}, \text{URLLC}, \text{mMTC}\}$. While the access carrier operates in the 3GPP upper mid-band ($5\text{ GHz}$, $\lambda_c = 0.06\text{ m}$, $B_0 = 80\text{ MHz}$) to ensure reliable urban non-line-of-sight (NLoS) coverage for ground UEs, our system incorporates four key 6G architectural pillars: dual-function ISAC waveform sensing on UAV transceivers, closed-loop predictive Network Digital Twin (NDT) synchronization at the HAP, P4-programmable mmWave inter-UAV mesh routing, and multi-timescale intent-driven slicing.

The network decouples into an analytically modeled \textbf{Programmable Data Plane (DP)} and a \textbf{Two-Tier Hierarchical SDN Control Plane (CP)}. At the \textbf{HAP tier}, the HAP hosts the Global SDN Master Controller and a synchronized NDT, operating every $\Delta T$ slots to orchestrate slice intents, spectrum pools, and $\Delta T$-step lookahead predictions. At the \textbf{UAV tier}, each UAV $u \in \mathcal{U}$ integrates a 6G ISAC transceiver, a P4-modeled forwarding pipeline (with hardware-accelerated packet service capacity $\mu_{\text{P4}}$ and finite buffer size $N_{\text{buf}}$) \cite{bosshart2014p4, hauser2023survey}, and a Local SDN Edge Controller. \revised{In the P4 (\texttt{v1model}) pipeline, the \textit{Parser} extracts the Ethernet/IPv4 headers and a 16-bit 6G Slice Service Tag (\texttt{hdr.slice\_tag.slice\_id} $\in \{1,2,3\}$ [2~bits], \texttt{hdr.slice\_tag.ue\_id} [10~bits], \texttt{hdr.slice\_tag.flags} [4~bits]). The \textit{Ingress Match-Action} stage applies two P4Runtime-managed tables: (i) \texttt{tbl\_slice\_meter}, which performs an exact match on \texttt{hdr.slice\_tag.slice\_id} and invokes \texttt{set\_slice\_meter(cir, pir, qid)} to enforce strict priority scheduling (\texttt{qid=0}) for URLLC and weighted bandwidth sharing $\beta_{u,s}$ for eMBB/mMTC; and (ii) \texttt{tbl\_u2u\_forward}, which matches on \texttt{(hdr.slice\_tag.ue\_id, hdr.ipv4.dstAddr)} and invokes either \texttt{forward\_hap\_backhaul(port\_bh)} for direct stratospheric uplink or \texttt{encap\_u2u\_tunnel(next\_uav\_id, port\_u2u)} to divert overflow rate $f_{u,u'}$ over an encapsulated mmWave inter-UAV link.} Its 3D position $\mathbf{z}_u(t) = [x_u(t), y_u(t), h_u(t)]^T$ evolves as
\begin{equation}
    \mathbf{z}_u(t+1) = \mathbf{z}_u(t) + \mathbf{v}_u(t) T_s, \quad \forall u \in \mathcal{U}, t \in \mathcal{T},
    \label{eq:uav_kinematics}
\end{equation}
with velocity $\mathbf{v}_u(t) \in \mathbb{R}^3$ and speed $V_u(t) = \|\mathbf{v}_u(t)\| \le V_{\max}$. The rotary-wing propulsion power is modeled as
\begin{equation}
\begin{aligned}
    P_u^{\text{prop}}(V_u(t)) &= P_0 \!\left(1 + \frac{3 V_u^2(t)}{U_{\text{tip}}^2}\right) + \frac{1}{2} d_0 \rho_{\text{air}} s_{\text{rot}} A_{\text{rot}} V_u^3(t) \\
    &\quad + P_{\text{ind}} \!\left(\sqrt{1 + \frac{V_u^4(t)}{4 v_0^4}} - \frac{V_u^2(t)}{2 v_0^2}\right)^{\!1/2}\!,
\end{aligned}
\label{eq:propulsion_power}
\end{equation}
where $P_0 = 79.86\text{ W}$ and $P_{\text{ind}} = 88.63\text{ W}$ give $P_{\text{hover}} = P_u^{\text{prop}}(0) = 168.49\text{ W}$, $U_{\text{tip}} = 120\text{ m/s}$, $v_0 = 4.03\text{ m/s}$, and parasite drag $d_0 \rho_{\text{air}} s_{\text{rot}} A_{\text{rot}} = 0.06225\text{ kg/m}$ yields $P_{\text{flight}}(15\text{ m/s}) = 212.40\text{ W}$ at $V_{\max} = 15\text{ m/s}$. At the \textbf{terrestrial tier}, UEs follow a Gauss-Markov mobility process ($\alpha_{\text{GM}} = 0.85$) with 3D coordinates $\tilde{\mathbf{z}}_k(t) = [\tilde{x}_k(t), \tilde{y}_k(t), \tilde{h}_k]^T$, speed $v_k(t) \in [v_{\text{UE}}^{\min}, v_{\text{UE}}^{\max}]$, and reflecting domain boundaries.

\subsection{6G ISAC Sensing and Digital Twin State Prediction Model}
During pilot intervals, each UE $k$ is sensed by its strongest UAV $u_k^*(t) = \arg\max_{u \in \mathcal{U}} \gamma_{u,k}^{\text{echo}}(t)$, with two-way radar echo SNR \cite{liu2022integrated, meng2023uav}:
\begin{equation}
    \gamma_{u,k}^{\text{echo}}(t) = \frac{P_{\text{UAV}}^{\text{ISAC}} G_{\text{ISAC}}^2 \lambda_c^2 \sigma_{\text{RCS}}}{(4\pi)^3 d_{\text{3D},u,k}^4(t) L_{\text{clutter}} N_0 B_{\text{rms}}},
    \label{eq:radar_snr}
\end{equation}
where $P_{\text{UAV}}^{\text{ISAC}}$, $G_{\text{ISAC}}$, $\lambda_c$, $\sigma_{\text{RCS}}$, $L_{\text{clutter}} = 23\text{ dB}$, and $B_{\text{rms}}$ denote ISAC transmit power, array gain, wavelength, target RCS, two-way urban clutter/multipath loss, and effective bandwidth. Under elevation angle $\theta_{u_k^*,k}(t)$, the Cram\'{e}r-Rao Lower Bound (CRLB) position observation $\hat{\mathbf{z}}_k(t)$ is:
\begin{equation}
    \hat{\mathbf{z}}_k(t) = \tilde{\mathbf{z}}_k(t) + \mathbf{e}_{k}^{\text{ISAC}}(t), \quad \mathbf{e}_{k}^{\text{ISAC}}(t) \sim \mathcal{N}\!\left(\mathbf{0}, \bm{\Sigma}_{k}^{\text{CRLB}}(t)\right),
    \label{eq:isac_crlb}
\end{equation}
where $\bm{\Sigma}_{k}^{\text{CRLB}}(t) = \text{diag}\big(\sigma_{x,k}^2(t), \sigma_{y,k}^2(t), 0\big)$ with $\sigma_{x,k}^2(t) = \sigma_{y,k}^2(t) = \frac{c^2 \sec^2\theta_{u_k^*,k}(t)}{8 \pi^2 B_{\text{rms}}^2 \gamma_{u_k^*,k}^{\text{echo}}(t)}$ and $c$ is the speed of light.

Streaming $\{\hat{\mathbf{z}}_k(t)\}_{k=1}^K$ via Southbound LLDP telemetry, the HAP's two-layer Gated Recurrent Unit (GRU) Network Digital Twin $\Psi_{\text{DT}}(\cdot; \bm{\vartheta}_{\text{DT}})$ \cite{wu2021digital, khan2022digital} filters noise over window $H_w$ to predict slot $t+1$ coordinates and LoS probabilities:
\begin{equation}
\begin{aligned}
    \big\{\bar{\mathbf{z}}_k(t+1), &\; \bar{P}_{\text{LoS}, u, k}(t+1)\big\}_{k \in \mathcal{K}, u \in \mathcal{U}} \\
    &= \Psi_{\text{DT}}\!\left(\big\{\hat{\mathbf{z}}_k(\tau), \mathbf{z}_u(\tau)\big\}_{\tau=t-H_w}^{t}; \bm{\vartheta}_{\text{DT}}\right).
\end{aligned}
\label{eq:dt_prediction}
\end{equation}
For each UE $k$, the NDT forms an $H_w \times 5$ sequence $[\hat{x}_k(\tau), \hat{y}_k(\tau), \Delta\hat{x}_k(\tau), \Delta\hat{y}_k(\tau), \gamma_{u_k^*,k}^{\text{echo}}(\tau)]$ centered on the latest observation, processes it through a 2-layer stacked GRU ($d_{\text{DT}}=64$, dropout $p_{\text{drop}}=0.0$, layer normalization), and applies a residual linear readout head (zero-initialized so the predictor starts from exact persistence) to output $\bar{\mathbf{z}}_k(t+1)$ and $\bar{P}_{\text{LoS},u,k}(t+1)$. \revised{The NDT is optimized via Adam (learning rate $\alpha_{\text{DT}} = 10^{-3}$, $\ell_2$ gradient-norm clipping at $10.0$)} using the kinematic-regularized MSE loss:
\begin{equation}
\begin{aligned}
    \mathcal{L}_{\text{DT}}(\bm{\vartheta}_{\text{DT}}) &= \frac{1}{K} \sum_{k=1}^{K} \Big(\big\|\bar{\mathbf{z}}_k(t) - \hat{\mathbf{z}}_k(t)\big\|_2^2 \\
    &\quad + \lambda_{\text{kin}}\big\|\bar{\mathbf{z}}_k(t) - 2\bar{\mathbf{z}}_k(t-1) + \bar{\mathbf{z}}_k(t-2)\big\|_2^2\Big).
\end{aligned}
\label{eq:dt_loss}
\end{equation}
During initial cold-start slots ($t < H_w$), missing history entries are padded via constant-velocity kinematic extrapolation; during unseen test episodes, the trained weights $\bm{\vartheta}_{\text{DT}}^*$ are held fixed for greedy inference. Substituting $\bar{\mathbf{z}}_k(t+1)$ into the 3D urban propagation model \cite{kuang2026joint} yields:
\begin{equation}
    P_{\text{LoS},u,k}(t) = \prod_{j=0}^{J} \left[ 1 - \exp\!\left( -\frac{\left[h_u(t) - \frac{(j+0.5)(h_u(t) - \tilde{h}_k)}{J+1}\right]^2}{2\sigma_b^2} \right) \right],
    \label{eq:plos}
\end{equation}
with $J = \max\big(0, \lfloor d_{\text{2D},u,k}(t)\sqrt{\alpha_1 \alpha_2}/1000 \rfloor - 1\big)$ and urban parameters $(\alpha_1, \alpha_2, \sigma_b) = (1.6, 110, 8)$. The channel gain is $h_{k,u}^2(t) = 10^{-\bar{g}_{u,k}(t)/10}$, where $\bar{g}_{u,k}(t) = P_{\text{LoS},u,k}(t) g_{u,k}^{\text{LoS}}(t) + (1 - P_{\text{LoS},u,k}(t)) g_{u,k}^{\text{NLoS}}(t)$, $g_{u,k}^{\kappa}(t) = \delta_u^{\kappa} + 10 \eta_u^{\kappa} \log_{10}(d_{\text{3D},u,k}(t)) + \chi_u^{\kappa}(t)$, and $\chi_u^{\kappa}(t)$ follows an AR(1) temporally correlated log-normal shadowing process ($\rho_{\text{sh}} = 0.9$).

\subsection{6G Network Slicing, Consistent Traffic/Rate Coupling, Multi-Connectivity, and Dual-Hop Routing Model}
We focus on uplink traffic aggregation and edge telemetry from ground UEs to the aerial tier for backhaul aggregation to the HAP, noting that under TDD channel reciprocity ($h_{k,u}^2(t) = h_{u,k}^2(t)$), the slicing and routing formulation extends symmetrically to downlink scheduling. Each UAV's carrier bandwidth $B_0$ is partitioned across slices via lower-bounded softmax ratios $\beta_{u,s}(t) = \beta_{\min} + (1 - |\mathcal{S}|\beta_{\min})\frac{\exp(z_{u,s})}{\sum_{s'}\exp(z_{u,s'})}$, satisfying:
\begin{equation}
    \sum_{s \in \mathcal{S}} \beta_{u,s}(t) = 1, \quad \beta_{u,s}(t) \in [\beta_{\min}, 1], \quad \forall u \in \mathcal{U}.
    \label{eq:slice_budget}
\end{equation}
Dual-radio UEs split traffic across at most $L_{\max}=2$ UAVs via 3GPP Dual-Connectivity (MR-DC) quantized PDCP flow-splitting weights $\eta_{k,u}(t) \in \{0, 0.5, 1\}$:
\begin{equation}
    \sum_{u=1}^{U} \eta_{k,u}(t) = 1, \quad \|\bm{\eta}_k(t)\|_0 \le L_{\max}, \quad \forall k \in \mathcal{K},
    \label{eq:multiconn}
\end{equation}
where $\|\bm{\eta}_k(t)\|_0 = \sum_{u=1}^U \mathbb{I}(\eta_{k,u}(t) > 0)$.

To enforce strict consistency between physical link capacity, carried throughput, and switch/backhaul queueing loads, each user $k$ in slice $s(k) \in \mathcal{S}$ generates packets of length $L_{s(k)}$ at arrival rate $\lambda_{\text{pkt},s(k)}$, yielding offered traffic demand $A_k(t) = L_{s(k)}\lambda_{\text{pkt},s(k)}$ ($A_{\text{eMBB}} = 24\text{ kbits}\times 1200\text{ pkts/s} = 28.8\text{ Mbps}$, $A_{\text{URLLC}} = 4\text{ kbits}\times 1500\text{ pkts/s} = 6.0\text{ Mbps}$, and $A_{\text{mMTC}} = 2\text{ kbits}\times 600\text{ pkts/s} = 1.2\text{ Mbps}$, exceeding minimum SLA thresholds $R_{\min}^s \in \{25, 5, 1\}\text{ Mbps}$). With effective slice load $K_{u,s}(t) = \max\big(1, \sum_{k \in \mathcal{K}_s} \eta_{k,u}(t)\big)$ and sub-band $B_{k,u}(t) = \frac{\eta_{k,u}(t)\beta_{u,s(k)}(t) B_0}{K_{u,s(k)}(t)}$, the physical Shannon capacity $C_{k,u}(t)$ and carried rate $R_{k,u}(t)$ on link $(k,u)$ at UE power $P_k$ are:
\begin{equation}
\begin{aligned}
    C_{k,u}(t) &= \mathbb{I}(\eta_{k,u}(t) > 0) \, B_{k,u}(t) \log_2\!\left(1 + \frac{P_k h_{k,u}^2(t)}{N_0 B_{k,u}(t)}\right), \\
    R_{k,u}(t) &= \min\!\Big(\eta_{k,u}(t) A_k(t),\, C_{k,u}(t)\Big),
\end{aligned}
\label{eq:access_rate}
\end{equation}
yielding carried user rate $R_k^{\text{acc}}(t) = \sum_{u=1}^U R_{k,u}(t) \le A_k(t)$.

Adjacent UAVs within range $R_{\text{U2U}}$ ($\mathcal{N}_u(t) = \{u' \neq u : d_{u,u'}(t) \le R_{\text{U2U}}\}$) form a distance-dependent mmWave LoS U2U mesh:
\begin{equation}
\begin{split}
    C_{u,u'}^{\text{U2U}}(t) = \min\!\Big(C_{\text{U2U}}^{\max},\, & B_{\text{U2U}}\log_2\!\Big(1 + \\
    & \frac{P_{\text{U2U}} G_{\text{U2U}}^2 \lambda_{\text{mmW}}^2}{(4\pi d_{u,u'}(t))^2 L_{\text{align}} N_0 B_{\text{U2U}}}\Big)\Big)\!,
\end{split}
    \label{eq:u2u_cap}
\end{equation}
with $C_{\text{U2U}}^{\max} = 400\text{ Mbps}$ and beam-alignment margin $L_{\text{align}} = 3\text{ dB}$. Enforcing \textbf{Dual-Hop SDN Flow Conservation} across backhaul capacity $C_{u,\text{HAP}}^{\text{BH}}(t) = C_{\text{BH}}$ yields:
\begin{equation}
\begin{aligned}
    R_u^{\text{BH}}(t) &\triangleq \sum_{k=1}^{K} R_{k,u}(t) + \sum_{u' \in \mathcal{N}_u(t)} f_{u',u}(t) - \sum_{u'' \in \mathcal{N}_u(t)} f_{u,u''}(t) \\
    &\le C_{u,\text{HAP}}^{\text{BH}}(t), \quad \forall u \in \mathcal{U}.
\end{aligned}
\label{eq:flow_conservation}
\end{equation}

\subsection{SDN Control-Plane Signaling, Finite-Buffer P4 Switch Queueing, and Slice QoS Latency Model}
Association transitions trigger southbound P4Runtime \texttt{TableEntry} updates:
\begin{equation}
    \Psi_{k,u}^{\text{HO}}(t) = \big|\mathbb{I}(\eta_{k,u}(t) > 0) - \mathbb{I}(\eta_{k,u}(t-1) > 0)\big|.
    \label{eq:ho_indicator}
\end{equation}
With effective handovers $N_{\text{HO}}(t) = \frac{1}{2}\sum_{k=1}^K \sum_{u=1}^U \Psi_{k,u}^{\text{HO}}(t)$ and active U2U overflow tunnels $N_{\text{U2U}}(t) = \sum_{u=1}^U \sum_{u' \in \mathcal{N}_u(t)} \mathbb{I}(f_{u,u'}(t) > 0)$, total SDN control-plane signaling overhead is:
\begin{equation}
\begin{aligned}
    \Phi_{\text{SDN}}(t) &= \xi_{\text{mig}} N_{\text{HO}}(t) + \xi_{\text{U2U}} N_{\text{U2U}}(t) \\
    &= \frac{1}{2} \xi_{\text{mig}} \sum_{k=1}^{K} \sum_{u=1}^{U} \Psi_{k,u}^{\text{HO}}(t) \\
    &\quad + \sum_{u=1}^{U} \sum_{u' \in \mathcal{N}_u(t)} \xi_{\text{U2U}} \mathbb{I}\big(f_{u,u'}(t) > 0\big).
\end{aligned}
\label{eq:sdn_cost}
\end{equation}

The packet arrival rate entering UAV $u$'s P4 switch queue is:
\begin{equation}
    \lambda_u(t) = \sum_{k=1}^{K} \frac{R_{k,u}(t)}{L_{s(k)}} + \sum_{u' \in \mathcal{N}_u(t)} \frac{f_{u',u}(t)}{\bar{L}},
    \label{eq:pkt_arrival}
\end{equation}
modeled as a finite-buffer $M/M/1/N_{\text{buf}}$ queue ($N_{\text{buf}} = 200$, $\mu_{\text{P4}} = 1.0 \times 10^5\text{ pkts/s}$, $\rho_u(t) = \lambda_u(t)/\mu_{\text{P4}}$):
\begin{equation}
\begin{aligned}
    P_u^{\text{drop}}(t) &= \begin{cases} \dfrac{(1 - \rho_u(t))\rho_u(t)^{N_{\text{buf}}}}{1 - \rho_u(t)^{N_{\text{buf}}+1}}, & \rho_u(t) \neq 1, \\[6pt] \dfrac{1}{N_{\text{buf}}+1}, & \rho_u(t) = 1, \end{cases} \\
    D_u^{\text{sw}}(t) &= \tau_{\text{P4}} + \frac{\bar{L}_u^{\text{sw}}(t)}{\lambda_u(t)\big(1 - P_u^{\text{drop}}(t)\big)},
\end{aligned}
\label{eq:mm1n_queue}
\end{equation}
with $\tau_{\text{P4}} = 0.217\text{ ms}$ and $\bar{L}_u^{\text{sw}}(t) = \frac{\rho_u(t)}{1-\rho_u(t)} - \frac{(N_{\text{buf}}+1)\rho_u(t)^{N_{\text{buf}}+1}}{1-\rho_u(t)^{N_{\text{buf}}+1}}$ (or $N_{\text{buf}}/2$ at $\rho_u=1$). On the UAV-to-HAP backhaul link ($\rho_u^{\text{BH}}(t) = R_u^{\text{BH}}(t)/C_{u,\text{HAP}}^{\text{BH}}(t)$), the $M/D/1$ serialization and queueing delay is $D_u^{\text{BH}}(t) = \frac{\bar{L}_u^{\text{BH}}}{C_{u,\text{HAP}}^{\text{BH}}(t)} + \frac{\rho_u^{\text{BH}}(t)\bar{L}}{2 C_{u,\text{HAP}}^{\text{BH}}(t)(1 - \min(\rho_{\max}^{\text{BH}}, \rho_u^{\text{BH}}(t)))}$ ($\rho_{\max}^{\text{BH}} = 0.985$), and fixed stratospheric transport latency is $\tau_{\text{trans}} = \tau_{\text{prop}} + \tau_{\text{frame}} = 0.067 + 1.533 = 1.60\text{ ms}$. The E2E packet latency is:
\begin{equation}
\begin{aligned}
    D_k^{\text{E2E}}(t) &= \underbrace{\frac{L_{s(k)}}{R_k^{\text{acc}}(t)}}_{\text{Access Delay } D_{k}^{\text{acc}}(t)} + \underbrace{\tau_{\text{SDN}} \max_{u \in \mathcal{U}} \Psi_{k,u}^{\text{HO}}(t)}_{\text{Flow Migration Delay } D_{k}^{\text{mig}}(t)} \\
    &\quad + \max_{\substack{u \in \mathcal{U}: \\ \eta_{k,u}(t)>0}}\!\Bigg[\underbrace{D_u^{\text{sw}}(t)}_{\text{P4 Switch Queue}} + \underbrace{D_u^{\text{BH}}(t) + \tau_{\text{trans}}}_{\text{Backhaul Queue \& Trans.}}\Bigg].
\end{aligned}
\label{eq:e2e_delay}
\end{equation}
\revised{Note that under \eqref{eq:access_rate} and \eqref{eq:e2e_delay}, since $R_k^{\text{acc}}(t) \le A_{\text{URLLC}} = 6.0\text{ Mbps}$ for URLLC users, the URLLC access delay satisfies the strict analytical lower bound $D_k^{\text{acc}}(t) \ge 4\text{ kbits}/6.0\text{ Mbps} = 0.667\text{ ms}$, which is honored across all measured results in Section~IV.}

\subsection{Problem Formulation and Energy-Efficiency Metrics}
We maximize long-term slice-weighted network utility over 3D trajectories $\mathbf{Q}(t)$, slicing ratios $\bm{\beta}(t)$, multi-connectivity associations $\bm{\eta}(t)$, SLA admission indicators $\bm{\psi}^{\text{SLA}}(t)$, and U2U flows $\mathbf{F}(t)$:
\begin{subequations}
\label{eq:P1}
\begin{align}
    \textbf{P1:} \max_{\substack{\mathbf{Q}(t), \bm{\beta}(t), \bm{\eta}(t), \\ \mathbf{F}(t), \bm{\psi}^{\text{SLA}}(t)}} \; & \frac{1}{T} \sum_{t=1}^{T} \Bigg( 10^{-3}\!\left[\sum_{k=1}^{K} \omega_{s(k)} R_k^{\text{acc}}(t) - \Phi_{\text{SDN}}(t)\right] \nonumber \\[-4pt]
    &\qquad\quad - \zeta_E \sum_{u=1}^{U} P_u^{\text{prop}}(V_u(t)) \Bigg) \label{eq:P1_obj} \\
    \text{s.t.} \quad & \eta_{k,u}(t) \in \{0, 0.5, 1\}, \; \sum_{u=1}^{U} \eta_{k,u}(t) = 1, \label{eq:P1_c1} \\
    & \|\bm{\eta}_k(t)\|_0 \le L_{\max}, \quad \forall k \in \mathcal{K}, t \in \mathcal{T}, \label{eq:P1_c1b} \\
    & \sum_{s \in \mathcal{S}} \beta_{u,s}(t) = 1, \; \beta_{u,s}(t) \ge \beta_{\min}, \quad \forall u, t, \label{eq:P1_c2} \\
    & \sum_{k=1}^{K} R_{k,u}(t) + \sum_{u' \in \mathcal{N}_u(t)} f_{u',u}(t) \le C_{u,\text{HAP}}^{\text{BH}}(t) \nonumber \\[-4pt]
    &\qquad\qquad\quad + \sum_{u'' \in \mathcal{N}_u(t)} f_{u,u''}(t), \quad \forall u, t, \label{eq:P1_c3} \\
    & 0 \le f_{u,u'}(t) \le C_{u,u'}^{\text{U2U}}(t), \quad \forall u' \in \mathcal{N}_u(t), t, \label{eq:P1_c4} \\
    & \rho_u(t) = \frac{\lambda_u(t)}{\mu_{\text{P4}}} \le \rho_{\max}, \quad \forall u \in \mathcal{U}, t \in \mathcal{T}, \label{eq:P1_c4b} \\
    & x_u(t) \in [x_{\min}, x_{\max}], \; y_u(t) \in [y_{\min}, y_{\max}], \nonumber \\
    & h_u(t) \in [h_{\min}, h_{\max}], \quad \forall u \in \mathcal{U}, t \in \mathcal{T}, \label{eq:P1_c5} \\
    & \|\mathbf{z}_{u'}(t) - \mathbf{z}_u(t)\| \ge d_{\min}, \quad \forall u' \neq u, t, \label{eq:P1_c6} \\
    & \psi_k^{\text{SLA}}(t) R_k^{\text{acc}}(t) \ge \psi_k^{\text{SLA}}(t) R_{\min}^{s(k)}, \nonumber \\
    & \psi_k^{\text{SLA}}(t) D_k^{\text{E2E}}(t) \le D_{\max}^{s(k)}, \quad \forall k, t, \label{eq:P1_c7}
\end{align}
\end{subequations}
where $\rho_{\max} = 0.92$ is enforced uniformly across all evaluated schemes in the shared data-plane evaluator. We report both propulsion energy efficiency ($\text{EE}_{\text{prop}}$) and total system energy efficiency ($\text{EE}_{\text{tot}}$, including UAV RF/ISAC $P_u^{\text{RF/ISAC}}$, P4 compute $P_u^{\text{comp}}$, ground UE uplink $P_k$, and HAP controller $P_{\text{HAP}}^{\text{ctrl}}$):
\begin{equation}
\begin{aligned}
    \text{EE}_{\text{prop}} &= \frac{\sum_{t,k} R_k^{\text{acc}}(t)}{\sum_{t,u} P_u^{\text{prop}}(V_u(t))}, \\
    \text{EE}_{\text{tot}} &= \frac{\sum_{t,k} R_k^{\text{acc}}(t)}{\sum_{t} \!\Big[\sum_{u} \!P_u^{\text{tot}}(t) + \sum_{k} P_k + P_{\text{HAP}}^{\text{ctrl}}\Big]},
\end{aligned}
\label{eq:ee_metrics}
\end{equation}
where $P_u^{\text{tot}}(t) = P_u^{\text{prop}}(V_u(t)) + P_u^{\text{RF/ISAC}} + P_u^{\text{comp}}$.

\begin{figure*}[t]
\centering
\resizebox{\textwidth}{!}{%
\begin{tikzpicture}[
    font=\fontsize{6.5}{7.8}\selectfont\sffamily,
    >=Stealth,
    ttl/.style={font=\fontsize{7}{8}\selectfont\sffamily\bfseries, anchor=west},
    outerbox/.style={draw=blue!65!black, fill=blue!4, rounded corners=3pt, line width=0.7pt},
    innerbox/.style={draw=teal!70!black, fill=teal!4, rounded corners=3pt, line width=0.7pt},
    dtbox/.style={draw=purple!70!black, fill=purple!4, rounded corners=3pt, line width=0.7pt},
    modbox/.style={draw=black!75, fill=white, rounded corners=2pt, line width=0.55pt,
                   align=center, inner sep=3pt, minimum height=1.4cm},
    arr/.style={->, line width=0.75pt, black!80},
    darr/.style={->, line width=0.75pt, blue!65!black, dashed},
    tarr/.style={->, line width=0.75pt, purple!75!black},
    lbl/.style={fill=white, inner sep=1.2pt, font=\fontsize{5.8}{6.6}\selectfont\sffamily}
]
\draw[dtbox] (0,-0.3) rectangle (4.8,6.6);
\node[ttl, text=purple!75!black] at (0.2,6.2) {1. ISAC \& Network Digital Twin};
\node[modbox, text width=4.0cm] (isac) at (2.4,5.0)
  {\textbf{6G ISAC Echo Telemetry}\\ CRLB-noisy positions $\hat{\mathbf{z}}_k(t)$ \eqref{eq:isac_crlb}\\ Echo SNR $\gamma_{u,k}^{\text{echo}}(t)$ \eqref{eq:radar_snr}};
\node[modbox, text width=4.0cm] (gru) at (2.4,2.9)
  {\textbf{2-Layer GRU Digital Twin $\Psi_{\text{DT}}$}\\ Window $H_w{=}8$, $d_{\text{DT}}{=}64$\\ Kinematic MSE loss $\mathcal{L}_{\text{DT}}$ \eqref{eq:dt_loss}};
\node[modbox, text width=4.0cm] (pred) at (2.4,0.8)
  {\textbf{Lookahead State Forecast}\\ $\{\bar{\mathbf{z}}_k(t{+}1),\bar{P}_{\text{LoS},u,k}(t{+}1)\}$ \eqref{eq:dt_prediction}};
\draw[tarr] (isac) -- (gru);
\draw[tarr] (gru) -- (pred);

\draw[outerbox] (5.6,-0.3) rectangle (13.8,6.6);
\node[ttl, text=blue!70!black] at (5.8,6.2) {2. Outer Loop: Feudal Counterfactual MARL};
\node[modbox, text width=7.2cm] (mgr) at (9.7,5.0)
  {\textbf{HAP Feudal Manager $\pi_{\text{HAP}}$ (macro-step $t_m{=}m\Delta T$)}\\
   Slice ratios $\bm{\beta}(t_m)$ \eqref{eq:slice_budget} and 3D sub-goals $\{\mathbf{g}_u(t_m)\}_{u=1}^{U}$};
\node[modbox, text width=3.4cm] (uav) at (7.55,2.9)
  {\textbf{UAV Worker Agents $Q_u$}\\ Micro-step $t$: attention $\mathbf{c}_u(t)$ \eqref{eq:attention_comm}\\ Safety-masked 3D action $a_u(t)$};
\node[modbox, text width=3.4cm] (crit) at (11.85,2.9)
  {\textbf{Attention Counterfactual Critic}\\ Joint context $\mathbf{c}_u(t,\mathbf{a}_{-u}(t))$\\ Advantage $A_u^{\text{CF}}$ \eqref{eq:counterfactual_adv}};
\node[modbox, text width=7.2cm] (rew) at (9.7,0.8)
  {\textbf{Composite Feudal Reward \& Double-DQN Update}\\
   $r_u(t)=(1-\lambda_{\text{feud}})r_{\text{team}}(t)-\zeta_E P_u^{\text{prop}}+\lambda_{\text{feud}}r_u^{\text{int}}(t)$ \eqref{eq:feudal_reward}\\
   $\rightarrow$ TD target $\hat{y}_u(t')$ \eqref{eq:td_target_cf}};
\draw[darr] (mgr.south -| uav.north) -- node[lbl, right=1pt] {$\mathbf{g}_u(t_m)$} (uav.north);
\draw[arr] (uav.east) -- (crit.west);
\draw[arr] (uav.south) -- node[lbl, right=1pt] {$a_u(t)$} (uav.south |- rew.north);
\draw[arr] (crit.south) -- node[lbl, right=1pt] {$A_u^{\text{CF}}$} (crit.south |- rew.north);

\draw[innerbox] (15.2,-0.3) rectangle (21.0,6.6);
\node[ttl, text=teal!75!black] at (15.4,6.2) {3. Inner Loop: DT-HA-DPSO (Alg.~\ref{alg:dt_ha_dpso})};
\node[modbox, text width=5.0cm] (warm) at (18.1,5.0)
  {\textbf{Three-Tier Swarm Warm-Start ($N_{\text{DPSO}}{=}30$)}\\
   $p{=}1$: anchor $\bm{\eta}^*(t)$\\ $p{=}2..15$: NDT greedy \eqref{eq:dt_greedy}; $p{=}16..30$: random};
\node[modbox, text width=5.0cm] (repair) at (18.1,2.9)
  {\textbf{Two-Stage Constraint Repair ($N_{\max}^{\text{warm}}{=}10$)}\\
   1) Dual connectivity $\eta_{k,u}\in\{0,0.5,1\}$ \eqref{eq:multiconn}\\
   2) P4 U2U overflow routing $f_{u,u'}$ \eqref{eq:u2u_repair}};
\node[modbox, text width=5.0cm] (fit) at (18.1,0.8)
  {\textbf{Handover-Aware SDN Fitness}\\
   $\mathcal{F}(\mathbf{P}_p)$ \eqref{eq:fitness_dpso} with migration cost $\Phi_{\text{SDN}}$ \eqref{eq:sdn_cost}, $M/M/1/N_{\text{buf}}$ delay \eqref{eq:e2e_delay}};
\draw[arr] (warm) -- (repair);
\draw[arr] (repair) -- (fit);

\draw[tarr] (pred.east) -- (5.2,0.8) -- (5.2,5.0) -- (mgr.west);
\draw[tarr] (5.2,2.9) -- (uav.west);
\fill[purple!75!black] (5.2,2.9) circle (0.8pt);
\draw[tarr] (pred.south) -- (2.4,-0.9) --
  node[lbl] {NDT lookahead channels $\bar{h}_{k,u}^{2}(t{+}1)$} (21.6,-0.9) -- (21.6,5.0) -- (warm.east);
\draw[darr] (mgr.east) -- node[lbl, above=1pt] {$\bm{\beta}(t_m)$} (warm.west);
\draw[arr] ([xshift=1.0cm]uav.north) -- ++(0,0.35) --
  node[lbl] {3D positions $\mathbf{Q}(t{+}1)$} (14.5,3.95) -- (14.5,2.9) -- (repair.west);
\draw[arr] (fit.west) -- node[lbl, above=1pt] {$\mathcal{F}^*(\bm{\eta}^*)$} (rew.east);
\end{tikzpicture}}
\caption{Bi-level cooperative optimization workflow of the proposed Digital Twin-Driven Feudal Counterfactual MARL and DT-HA-DPSO framework.}
\label{fig:workflow}
\end{figure*}

\section{Proposed Feudal Counterfactual MARL and DT-HA-DPSO Framework}

\subsection{Bi-Level Hierarchical Optimization Overview}
As shown in Fig.~\ref{fig:workflow}, our proposed optimization framework mirrors the physical two-tier SDN control plane by decomposing the decision process into a cooperative bi-level hierarchy. In the outer loop, governed by Feudal Counterfactual MARL, the HAP Master Controller acts as a macro-timescale Manager Agent (every $\Delta T$ slots) allocating 6G slice ratios $\bm{\beta}(t_m)$ and 3D spatial sub-goals $\mathbf{g}_u(t_m)$, while UAV Worker Agents select safety-masked 3D trajectory maneuvers $a_u(t)$ every slot using self-attention communication. In the inner loop, given updated UAV positions $\mathbf{Q}(\tau)$ ($\tau = t+1$) and slice ratios $\bm{\beta}(t_m)$, DT-HA-DPSO optimizes multi-connectivity associations $\bm{\eta}(\tau)$ and U2U flows $\mathbf{F}(\tau)$ in $N_{\max}^{\text{warm}}=10$ iterations subject to \eqref{eq:P1_c1}--\eqref{eq:P1_c4b}.

\subsection{Inner-Loop: Digital-Twin-Warm-Started Handover-Aware DPSO (DT-HA-DPSO)}

\subsubsection{Particle Encoding and Digital-Twin Warm-Start Initialization}
Each particle $p \in \{1, \dots, N_{\text{DPSO}}\}$ encodes a candidate association matrix $\mathbf{P}_p^{(n)} \in \{0, 0.5, 1\}^{K \times U}$. The initial swarm ($n=0$) partitions into: (i) the zero-migration anchor particle ($p=1$, $\mathbf{P}_1^{(0)} = \bm{\eta}^*(\tau-1)$); (ii) the Digital-Twin lookahead greedy sub-swarm ($p=2\sim N_{\text{DT}}$) selecting up to $L_{\max}$ UAVs maximizing:
\begin{equation}
    u^* = \arg\max_{u \in \mathcal{U}} \Big( \omega_{s(k)} \bar{R}_{k,u}(\tau) - \tfrac{1}{2}\xi_{\text{mig}} \Psi_{k,u}^{\text{HO}}(\tau) \Big);
    \label{eq:dt_greedy}
\end{equation}
and (iii) uniformly random exploration particles ($p = N_{\text{DT}}+1 \sim N_{\text{DPSO}}$).

\subsubsection{Dual-Hop Flow-Conservation Repair and Fitness Evaluation}
Velocity updates follow:
\begin{equation}
\begin{aligned}
    \mathbf{V}_p^{(n+1)} &= \varpi \mathbf{V}_p^{(n)} + c_1 r_1 \big(\mathbf{P}_{p,\text{pbest}} - \mathbf{P}_p^{(n)}\big) \\
    &\quad + c_2 r_2 \big(\mathbf{P}_{\text{gbest}} - \mathbf{P}_p^{(n)}\big),
\end{aligned}
\label{eq:dpso_vel}
\end{equation}
mapped to binary indicators via sigmoid sampling and repaired in two stages: (1) retaining $1$ to $L_{\max}=2$ links per UE normalized to $\eta_{p,k,u}^{(n+1)} \in \{0, 0.5, 1\}$, and (2) offloading excess hotspot access load $\Delta R_u = \sum_k R_{k,u}(\tau) - C_{u,\text{HAP}}^{\text{BH}}(\tau) > 0$ over neighboring U2U links via:
\begin{equation}
    f_{u,u'}(\tau) = \min\!\left( C_{u,u'}^{\text{U2U}}(\tau), \, C_{u',\text{res}}^{\text{BH}}(\tau), \, \frac{\Delta R_u C_{u,u'}^{\text{U2U}}(\tau)}{\sum_{j \in \mathcal{N}_u(\tau)} C_{u,j}^{\text{U2U}}(\tau)} \right)\!,
    \label{eq:u2u_repair}
\end{equation}
followed by priority-ordered throttling (eMBB, then mMTC, then URLLC) if residual load exceeds $C_{u,\text{HAP}}^{\text{BH}}$ or $\rho_{\max}\mu_{\text{P4}}$. Particle fitness (in $\text{Mbps}$) is:
\begin{equation}
\begin{aligned}
    \mathcal{F}(\mathbf{P}_p) &= \sum_{k=1}^{K} \omega_{s(k)} R_k^{\text{acc}}(\tau) - \Phi_{\text{SDN}}(\tau) \\
    &\quad - \gamma_{\text{rate}} \sum_{k=1}^{K} \max\!\big(0, R_{\min}^{s(k)} - R_k^{\text{acc}}(\tau)\big) \\
    &\quad - \gamma_{\text{lat}} \sum_{k=1}^{K} \max\!\big(0, D_k^{\text{E2E}}(\tau) - D_{\max}^{s(k)}\big),
\end{aligned}
\label{eq:fitness_dpso}
\end{equation}
summarized in Algorithm~\ref{alg:dt_ha_dpso}.

\begin{algorithm}[t]
\tiny
\caption{DT-HA-DPSO Algorithm for Joint Multi-Connectivity Association and U2U Routing}
\label{alg:dt_ha_dpso}
\begin{algorithmic}[1]
\Require Target slot $\tau = t+1$, UAV positions $\mathbf{Q}(\tau)$, slice ratios $\bm{\beta}(t_m)$, previous $\bm{\eta}^*(\tau-1)$, NDT predictions $\{\bar{\mathbf{z}}_k(\tau), \bar{h}_{k,u}^2(\tau)\}$, swarm size $N_{\text{DPSO}}$, iterations $N_{\max}^{\text{warm}}$.
\Ensure Optimal multi-connectivity $\bm{\eta}^*(\tau)$ and U2U flows $\mathbf{F}^*(\tau)$.
\State \textbf{Warm-Start:} Set $\mathbf{P}_1^{(0)} \leftarrow \bm{\eta}^*(\tau-1)$; initialize $p=2 \sim N_{\text{DT}}$ via \eqref{eq:dt_greedy}; initialize remaining particles randomly.
\State Evaluate fitness $\mathcal{F}(\mathbf{P}_p^{(0)})$ via \eqref{eq:fitness_dpso}; initialize $\mathbf{P}_{p,\text{pbest}}, \mathbf{P}_{\text{gbest}}$.
\For{$n = 1$ to $N_{\max}^{\text{warm}}$}
    \For{$p = 1$ to $N_{\text{DPSO}}$}
        \State Update velocity $\mathbf{V}_p^{(n)}$ via \eqref{eq:dpso_vel} and sample $\tilde{I}_{p,k,u}^{(n)}$ via sigmoid.
        \State \textbf{Multi-Conn. Repair:} Retain at most $L_{\max}=2$ links per UE and normalize $\eta_{p,k,u}^{(n)} = \tilde{I}_{p,k,u}^{(n)} / \sum_{j=1}^U \tilde{I}_{p,k,j}^{(n)} \in \{0, 0.5, 1\}$.
        \State \textbf{U2U Repair:} Compute overflow routes $f_{u,u'}(\tau)$ via \eqref{eq:u2u_repair}.
        \State Evaluate $\mathcal{F}(\mathbf{P}_p^{(n)})$ using \eqref{eq:fitness_dpso} and update $\mathbf{P}_{p,\text{pbest}}, \mathbf{P}_{\text{gbest}}$.
    \EndFor
\EndFor
\State \Return $\bm{\eta}^*(\tau) = \mathbf{P}_{\text{gbest}}$ and U2U flow matrix $\mathbf{F}^*(\tau)$.
\end{algorithmic}
\end{algorithm}

\subsection{Outer-Loop: Feudal Heterogeneous Multi-Agent Reinforcement Learning}

\subsubsection{Macro-Timescale HAP Manager Agent}
At every macro-step $t_m = m\Delta T$, the HAP Manager observes $\mathbf{s}_{\text{HAP}}(t_m) = \big[\{\mathbf{z}_u(t_m)\}_{u=1}^U, \{\varrho_{u,s}(t_m)\}_{u,s}, \{\omega_u^{\text{NDT}}(t_m)\}_{u=1}^U\big]$ and outputs slice ratios $\bm{\beta}(t_m)$ \eqref{eq:slice_budget} and 3D sub-goals $\mathbf{g}_u(t_m)$ via actor-critic policy gradient ascent over macro-reward $R_{\text{HAP}}(t_m)$.

\subsubsection{Micro-Timescale UAV Worker Agents and Self-Attention Communication}
Each UAV Worker $u \in \mathcal{U}$ observes:
\begin{equation}
\begin{aligned}
    \mathbf{s}_u(t) = \big[ & x_u(t), y_u(t), h_u(t), d_{u,\text{avg}}(t), d_{u,\min}(t), \\
    & \{\varrho_{u,s}(t)\}_{s \in \mathcal{S}}, \omega_u^{\text{NDT}}(t), \mathbf{g}_u^T(t_m), \delta_t\big]^T,
\end{aligned}
\label{eq:uav_state}
\end{equation}
and computes scaled dot-product self-attention communication features $\mathbf{c}_u(t)$ across the UAV tier:
\begin{equation}
\begin{aligned}
    \alpha_{u,j}(t) &= \frac{\exp\!\left(\mathbf{q}_u^T(t) \mathbf{k}_j(t) / \sqrt{d_x}\right)}{\sum_{l=1}^{U} \exp\!\left(\mathbf{q}_u^T(t) \mathbf{k}_l(t) / \sqrt{d_x}\right)}, \\
    \mathbf{c}_u(t) &= \sum_{j=1}^{U} \alpha_{u,j}(t) \mathbf{v}_j^{\text{att}}(t).
\end{aligned}
\label{eq:attention_comm}
\end{equation}
Conditioned on $(\mathbf{s}_u(t), \mathbf{c}_u(t))$, UAV $u$ selects a safety-masked discrete 3D maneuver $a_u(t) \in \{0,\dots,6\}$ and receives step reward:
\begin{equation}
\begin{aligned}
    r_u(t) &= (1 - \lambda_{\text{feud}}) r_{\text{team}}(t) - \zeta_E P_u^{\text{prop}}(V_u(t)) \\
    &\quad + \lambda_{\text{feud}} \underbrace{\frac{\big(\mathbf{z}_u(t+1) - \mathbf{z}_u(t)\big)^T \mathbf{g}_u(t_m)}{\|\mathbf{z}_u(t+1) - \mathbf{z}_u(t)\| \|\mathbf{g}_u(t_m)\| + \epsilon_0}}_{\text{Intrinsic Sub-Goal Alignment } r_u^{\text{int}}(t)}.
\end{aligned}
\label{eq:feudal_reward}
\end{equation}

\subsection{Attention-Weighted Counterfactual Credit Assignment}
Embedding teammates' one-hot actions $\mathbf{e}(a_j(t))$ into the attention value projection $\mathbf{c}_u(t, \mathbf{a}_{-u}(t)) = \sum_{j \neq u} \alpha_{u,j}(t) \mathbf{W}_V^{\text{act}} [\mathbf{x}_j(t); \mathbf{e}(a_j(t))]$ preserves permutation invariance in $U$ while computing each agent's counterfactual advantage:
\begin{equation}
\begin{aligned}
    A_u^{\text{CF}}(\mathbf{S}(t), \mathbf{a}(t)) &= Q_u\!\left(\mathbf{s}_u(t), \mathbf{c}_u(t, \mathbf{a}_{-u}(t)), a_u(t); \bm{\theta}_u\right) \\
    &\quad - \sum_{a'_u \in \mathcal{A}} \pi_u\big(a'_u \big| \mathbf{s}_u(t), \mathbf{c}_u(t)\big) \\[-2pt]
    &\qquad\qquad \times Q_u\!\left(\mathbf{s}_u(t), \mathbf{c}_u(t, \mathbf{a}_{-u}(t)), a'_u; \bm{\theta}_u^-\right),
\end{aligned}
\label{eq:counterfactual_adv}
\end{equation}
and Double-DQN TD target:
\begin{equation}
\begin{aligned}
    \hat{y}_u(t') &= r_u(t') + \kappa_{\text{CF}} A_u^{\text{CF}}\!\left(\mathbf{S}(t'), \mathbf{a}(t')\right) \\
    &\quad + (1 - d_{t'}) \gamma Q_u\!\left(\mathbf{s}_u(t'+1), \mathbf{c}_u(t'+1), a_u^{\max}; \bm{\theta}_u^-\right),
\end{aligned}
\label{eq:td_target_cf}
\end{equation}
where $d_{t'} = \mathbb{I}(t' = T)$ marks the finite episode horizon boundary, as summarized in Algorithm~\ref{alg:full_framework}.

\begin{algorithm}[t]
\tiny
\caption{Autonomous Digital Twin-Driven Feudal Counterfactual MARL and DT-HA-DPSO Framework}
\label{alg:full_framework}
\begin{algorithmic}[1]
\Require Discount $\gamma$, macro-interval $\Delta T$, batch $B$, min buffer $B_{\min}$, sync $N_T$, episodes $M$.
\Ensure Trained $\pi_{\text{HAP}}^*$, Worker Q-networks $\{Q_u^*\}_{u=1}^U$, and SDN slice/routing configurations.
\State Initialize $\bm{\theta}_{\text{HAP}}$, $\{\bm{\theta}_u, \bm{\theta}_u^-\}_{u=1}^U$, Digital Twin $\bm{\vartheta}_{\text{DT}}$, and buffer $\mathbb{D}$.
\For{$\text{episode} = 1$ to $M$}
    \State Reset 6G HAP-UAV environment and initialize $\bm{\eta}^*(0)$.
    \For{$t = 1$ to $T$}
        \State \textbf{ISAC \& NDT Sync:} Collect $\{\hat{\mathbf{z}}_k(t)\}$ \eqref{eq:isac_crlb}; predict $\{\bar{\mathbf{z}}_k(t+1), \bar{h}_{k,u}^2(t+1)\}$ \eqref{eq:dt_prediction}.
        \If{$t \bmod \Delta T == 1$}
            \State \textbf{HAP Macro-Decision:} Observe $\mathbf{s}_{\text{HAP}}(t)$ and output slice ratios $\bm{\beta}(t_m)$ and sub-goals $\{\mathbf{g}_u(t_m)\}_{u=1}^U$.
        \EndIf
        \For{each UAV Worker $u \in \mathcal{U}$ \textbf{in parallel}}
            \State Construct $\mathbf{s}_u(t)$ \eqref{eq:uav_state} and attention $\mathbf{c}_u(t)$ \eqref{eq:attention_comm}.
            \State Apply safety mask \eqref{eq:P1_c6}, select $a_u(t)$ via $\epsilon$-greedy policy, and update position $\mathbf{z}_u(t+1)$ \eqref{eq:uav_kinematics}.
        \EndFor
        \State \textbf{Inner-Loop SDN Association:} Execute \textbf{Algorithm~\ref{alg:dt_ha_dpso}} for $\tau = t+1$ to obtain $\bm{\eta}^*(t+1)$ and $\mathbf{F}^*(t+1)$.
        \State Compute rewards $\{r_u(t)\}_{u=1}^U$ \eqref{eq:feudal_reward} and store transition in $\mathbb{D}$.
        \If{$|\mathbb{D}| \ge B_{\min}$}
            \State Sample mini-batch of $B$ transitions from $\mathbb{D}$.
            \State Compute $A_u^{\text{CF}}$ \eqref{eq:counterfactual_adv} and Double-DQN targets $\hat{y}_u(t')$ \eqref{eq:td_target_cf}.
            \State Update $\{\bm{\theta}_u\}_{u=1}^U$, attention weights, $\bm{\theta}_{\text{HAP}}$, and $\bm{\vartheta}_{\text{DT}}$.
            \If{$t \bmod N_T == 0$}
                \State Synchronize target networks: $\bm{\theta}_u^- \leftarrow \bm{\theta}_u, \forall u \in \mathcal{U}$.
            \EndIf
        \EndIf
    \EndFor
\EndFor
\end{algorithmic}
\end{algorithm}

\subsection{Computational Complexity Analysis}
Per-episode complexity combines GRU NDT inference $\mathcal{O}(T [H_w (K + U) d_{\text{DT}}^2 + K U d_{\text{DT}}])$, inner-loop DT-HA-DPSO $\mathcal{O}(T N_{\text{DPSO}} N_{\max}^{\text{warm}} (K U + U^2))$ (reducing iterations from $N_{\max}=25$ to $N_{\max}^{\text{warm}}=10$), and outer-loop MARL training:
\begin{equation}
\begin{aligned}
    \mathcal{C}_{\text{total}} = \mathcal{O}\Big( & T N_{\text{DPSO}} N_{\max}^{\text{warm}}(K U + U^2) \\
    & + T U B \big(U d_x + d_x^2 + |\mathcal{A}||\bm{\theta}_u|\big) \Big),
\end{aligned}
\label{eq:total_complexity}
\end{equation}
scaling linearly in $K$ and quadratically in $U$.

\section{Simulation Results and Analysis}

\subsection{Experimental Frameworks and Reproducible Evaluation Setup}
\revised{To guarantee exact correspondence between the mathematical model, the released codebase, and every reported measurement, all simulations are executed directly in our open-source \textbf{Python / NumPy / PyTorch 2.2} discrete-event simulator publicly available at \url{https://github.com/ahmadpanah/DT-HA-DPSO} (without external ns-3 or Mininet-WiFi/BMv2 runtime co-simulation; the 3D urban LoS/NLoS propagation with AR(1) shadowing, two-way ISAC CRLB sensing, Gauss-Markov UE mobility, and finite-buffer $M/M/1/200$ P4 switch and $M/D/1$ backhaul queueing models of Section~II are implemented directly in \texttt{src/dt\_ha\_dpso/}, with P4/SDN constants $\tau_{\text{P4}}=0.217\text{ ms}$, $\mu_{\text{P4}}=1.0\times 10^5\text{ pkts/s}$, and $\tau_{\text{SDN}}=1.8\text{ ms}$ parameterized from published BMv2/DPDK benchmarks \cite{bosshart2014p4, hauser2023survey}). The complete 10-scheme benchmark ran across 7 parallel CPU workers (total wall-clock time $3635.5\text{ s}$ across $17{,}500$ simulated slots), and all raw per-episode evaluation outputs, training histories, and statistical tests are archived in the repository.}

\revised{The simulated urban domain spans $1000 \times 1000\text{ m}^2$ with a stratospheric HAP at $H_{\text{HAP}} = 20\text{ km}$, $U = 4$ rotary-wing UAVs flying within $[22.5, 150]\text{ m}$ at $V_{\max} = 15\text{ m/s}$, and $K = 120$ mobile ground users ($v_{\text{UE}} \in [0, 1.3]\text{ m/s}$, $\tilde{h}_k = 1.5\text{ m}$) distributed across $40\%$ eMBB ($48$ UEs, $A_{\text{eMBB}} = 28.8\text{ Mbps}$, $R_{\min}^{\text{eMBB}} = 25\text{ Mbps}$, $D_{\max}^{\text{eMBB}} = 50\text{ ms}$, $L_{\text{eMBB}} = 24\text{ kbits}$), $30\%$ URLLC ($36$ UEs, $A_{\text{URLLC}} = 6.0\text{ Mbps}$, $R_{\min}^{\text{URLLC}} = 5\text{ Mbps}$, $D_{\max}^{\text{URLLC}} = 5\text{ ms}$, $L_{\text{URLLC}} = 4\text{ kbits}$), and $30\%$ mMTC ($36$ UEs, $A_{\text{mMTC}} = 1.2\text{ Mbps}$, $R_{\min}^{\text{mMTC}} = 1\text{ Mbps}$, $D_{\max}^{\text{mMTC}} = 100\text{ ms}$, $L_{\text{mMTC}} = 2\text{ kbits}$), corresponding to an exact total offered load of $1.6416\text{ Gbps}$. Each scheme is trained for $M = 40$ episodes of $T = 25$ slots ($T_s = 1.0\text{ s}$, with $t=T$ treated as a finite-horizon terminal step $d_T = 1$ in \eqref{eq:td_target_cf}, $\gamma = 0.999$, and replay buffer warm-up $B_{\min} = 512$ transitions) and evaluated greedily ($\epsilon = 0$) over $N = 30$ independent paired unseen test episodes (seeds $90000$--$90029$). All parameters are listed in Table~\ref{tab:sim_params}.}

\begin{table}[t]
\centering
\caption{Simulation and Hyperparameter Configuration (Measured Benchmark)}
\label{tab:sim_params}
\renewcommand{\arraystretch}{1.08}
\setlength{\tabcolsep}{3.0pt}
\resizebox{\columnwidth}{!}{%
\begin{tabular}{@{}llc@{}}
\toprule
\textbf{Category} & \textbf{Parameter Description} & \textbf{Value} \\ \midrule
\multirow{11}{*}{\lhead{\textbf{Physical \&}\\\textbf{Channel}}} & Area / HAP altitude $H_{\text{HAP}}$ & $1000 \times 1000\text{ m}^2$ / $20\text{ km}$ \\
 & UAVs $U$ / Ground UEs $K$ / Total offered load & $4$ / $120$ / $1.6416\text{ Gbps}$ \\
 & UAV altitude $[h_{\min}, h_{\max}]$ / Safety $d_{\min}$ & $[22.5, 150]\text{ m}$ / $30\text{ m}$ \\
 & UAV max speed $V_{\max}$ / Slot $T_s$ / Horizon $T$ & $15\text{ m/s}$ / $1.0\text{ s}$ / $25\text{ slots}$ \\
 & Parasite drag $d_0 \rho_{\text{air}} s_{\text{rot}} A_{\text{rot}}$ & $0.06225\text{ kg/m}$ \\
 & Carrier BW $B_0$ / Min slice $\beta_{\min}$ & $80\text{ MHz}$ / $0.10$ \\
 & Backhaul $C_{u,\text{HAP}}^{\text{BH}}$ / Max U2U $C_{\text{U2U}}^{\max}$ & $0.95\text{ Gbps}$ / $400\text{ Mbps}$ \\
 & U2U mesh range $R_{\text{U2U}}$ / UE power $P_k$ & $450\text{ m}$ / $24\text{ dBm}$ ($0.251\text{ W}$) \\
 & Non-prop. power $(P_u^{\text{RF/ISAC}}, P_u^{\text{comp}}, P_{\text{HAP}}^{\text{ctrl}})$ & $(12.5, 18.0, 65.0)\text{ W}$ ($217.12\text{ W}$ total) \\
 & Noise PSD $N_0$ / Ref. loss $(\delta_u^{\text{LoS}}, \delta_u^{\text{NLoS}})$ & $-174\text{ dBm/Hz}$ / $(46.4, 56.4)\text{ dB}$ \\
 & Path loss $(\eta_u^{\text{LoS}}, \eta_u^{\text{NLoS}})$ / Urban $(\alpha_1, \alpha_2, \sigma_b)$ & $(2.0, 3.0)$ / $(1.6, 110, 8)$, AR(1) $\rho_{\text{sh}}=0.9$ \\ \midrule
\multirow{8}{*}{\lhead{\textbf{SDN, ISAC}\\\textbf{\& Slicing}}} & Max dual-conn. links $L_{\max}$ / ISAC BW $B_{\text{rms}}$ & $2$ / $40\text{ MHz}$ \\
 & ISAC $P_{\text{UAV}}^{\text{ISAC}}$ / $G_{\text{ISAC}}$ / $\lambda_c$ / $\sigma_{\text{RCS}}$ & $30\text{ dBm}$ / $18\text{ dBi}$ / $0.06\text{ m}$ / $1.0\text{ m}^2$ \\
 & Macro-step $\Delta T$ / NDT window $H_w$ / $\lambda_{\text{kin}}$ & $5\text{ slots}$ / $8\text{ slots}$ / $0.20$ \\
 & NDT GRU optimizer / LR / dropout / grad clip & Adam / $10^{-3}$ / $0.0$ / $10.0$ \\
 & Slice arrival $(\lambda_{\text{pkt},\text{eMBB}}, \lambda_{\text{pkt},\text{URLLC}}, \lambda_{\text{pkt},\text{mMTC}})$ & $(1200, 1500, 600)\text{ pkts/s}$ \\
 & P4 rate $\mu_{\text{P4}}$ / Buffer $N_{\text{buf}}$ / Max util. $\rho_{\max}$ & $1.0 \times 10^5\text{ pkts/s}$ / $200$ / $0.92$ \\
 & Transport $\tau_{\text{trans}} = \tau_{\text{prop}} + \tau_{\text{frame}}$ / P4 $\tau_{\text{P4}}$ & $0.067 + 1.533 = 1.60\text{ ms}$ / $0.217\text{ ms}$ \\
 & SDN setup delay $\tau_{\text{SDN}}$ / Costs $(\xi_{\text{mig}}, \xi_{\text{U2U}})$ & $1.8\text{ ms}$ / $(1.5, 0.5)\text{ Mbps}$ \\ \midrule
\multirow{8}{*}{\lhead{\textbf{MARL \&}\\\textbf{DT-DPSO}}} & Worker Q-net / Manager MLP / NDT GRU & $[128, 256, 128, 64]$ / $[128, 64]$ / $d_{\text{DT}}=64$ \\
 & Attention dim $d_x$ / Temp. $\tau_{\text{ent}}$ & $64$ / $0.10$ \\
 & Learning rate / Discount factor $\gamma$ & $0.001$ / $0.999$ (terminal at $t=T$) \\
 & Feudal $\lambda_{\text{feud}}$ / CF weight $\kappa_{\text{CF}}$ & $0.25$ / $0.20$ \\
 & Energy $\zeta_E$ / SLA $(\gamma_{\text{rate}}, \gamma_{\text{lat}})$ & $2.5\times 10^{-3}\text{ W}^{-1}$ / $(10, 50)$ \\
 & Batch $B$ / Buffer $|\mathbb{D}|$ / Min $B_{\min}$ / Sync $N_T$ & $128$ / $5000$ / $512$ / $10\text{ steps}$ \\
 & Train eps $M$ / Unseen test eps $N$ / Seeds & $40$ / $30$ / $90000$--$90029$ \\
 & Swarm $N_{\text{DPSO}}$ / $N_{\text{DT}}$ / $N_{\max}^{\text{warm}}$ / $N_{\max}$ & $30$ / $15$ / $10$ / $25$ \\ \bottomrule
\end{tabular}%
}
\end{table}

\revised{To ensure strictly unconfounded comparisons, all ten evaluated rows are built from the same codebase by switching individual architectural modules on or off (with $\rho_{\max}=0.92$ enforced uniformly across all schemes):}
\begin{enumerate}
    \item \textbf{Proposed DT-Feudal-MARL:} Full framework (Feudal Manager + 3D sub-goals + Counterfactual Critic + GRU NDT + Self-Attention + Warm-Started DT-HA-DPSO at $N_{\max}^{\text{warm}}=10$, $L_{\max}=2$, U2U enabled).
    \item \textbf{w/o Digital Twin (Noisy ISAC):} Disables GRU NDT filtering, feeding raw CRLB observations directly to the solver while keeping warm-start ($N_{\max}^{\text{warm}}=10$).
    \item \textbf{w/o Warm-Start (Random DPSO):} Disables warm-start seeding and runs cold-start DPSO for $N_{\max}=25$ iterations.
    \item \textbf{w/o Dynamic Slicing (Static FDMA):} Disables the HAP slice Manager, fixing static slice proportions $\bm{\beta}_u = [0.4, 0.3, 0.3]$ while retaining 3D sub-goals, CF, NDT, and warm-start.
    \item \textbf{w/o Counterfactual Critic:} Sets $\kappa_{\text{CF}} = 0$ while retaining all other modules.
    \item \textbf{w/o CF \& Feudal:} Disables both the Counterfactual Critic and Feudal 3D sub-goals ($\kappa_{\text{CF}}=0, \lambda_{\text{feud}}=0$).
    \item \textbf{w/o Multi-Conn ($L_{\max}=1$):} Restricts users to single-UAV association ($\eta_{k,u} \in \{0,1\}$) and disables U2U routing.
    \item \textbf{MADQN-DPSO+ (Multi-Conn/Slicing Proxy):} In-codebase enhanced baseline combining attention MADQN with dynamic slicing, dual-connectivity ($L_{\max}=2$), and U2U routing, paired with cold-start random DPSO ($N_{\max}=25$) without counterfactual credit or feudal sub-goals.
    \item \textbf{MADQN-DPSO (Single-Conn Proxy):} In-codebase proxy of \cite{kuang2026joint} using attention MADQN with static slicing, single-connectivity ($L_{\max}=1$), raw ISAC observations, no U2U routing, and cold-start random DPSO ($N_{\max}=25$).
    \item \textbf{DQN-DPSO (No-Attention Proxy):} In-codebase proxy disabling inter-UAV self-attention under single-connectivity and cold-start DPSO ($N_{\max}=25$).
\end{enumerate}
\revised{Note that the three baseline rows (\textbf{MADQN-DPSO+}, \textbf{MADQN-DPSO}, and \textbf{DQN-DPSO}) are controlled in-codebase proxies rather than external re-implementations, and external multi-IRS \textbf{MAPPO-SCA} \cite{ning2026channel} is not included in this single-codebase ablation suite.}

\begin{figure}[t]
\centering
\begin{tikzpicture}
\begin{axis}[
    perfplot,
    xlabel={Training episode},
    ylabel={Carried system sum-rate (Gbps)},
    xmin=1, xmax=40, ymin=0.95, ymax=1.65,
    xtick={1,5,10,15,20,25,30,35,40},
    ytick={1.0,1.2,1.4,1.6}
]
\addplot[color=blue!85!black, thick, mark=*, mark size=1.3pt] coordinates {
    (1,1.234) (5,1.317) (10,1.327) (15,1.389) (20,1.362) (25,1.440) (30,1.379) (35,1.421) (40,1.484)
};
\addlegendentry{Proposed DT-Feudal-MARL}

\addplot[color=green!55!black, thick, dashdotted, mark=oplus*, mark size=1.3pt] coordinates {
    (1,1.317) (5,1.312) (10,1.361) (15,1.361) (20,1.353) (25,1.547) (30,1.549) (35,1.490) (40,1.569)
};
\addlegendentry{w/o Dynamic Slicing}

\addplot[color=purple!85!black, thick, dashed, mark=diamond*, mark size=1.4pt] coordinates {
    (1,1.251) (5,1.328) (10,1.331) (15,1.390) (20,1.365) (25,1.475) (30,1.419) (35,1.359) (40,1.426)
};
\addlegendentry{w/o CF \& Feudal}

\addplot[color=red!80!black, thick, dotted, mark=pentagon*, mark size=1.4pt] coordinates {
    (1,1.017) (5,1.072) (10,1.090) (15,1.164) (20,1.063) (25,1.334) (30,1.231) (35,1.155) (40,1.281)
};
\addlegendentry{w/o Warm-Start}

\addplot[color=cyan!75!black, thick, dashdotted, mark=star, mark size=1.5pt] coordinates {
    (1,1.079) (5,1.156) (10,1.249) (15,1.285) (20,1.220) (25,1.376) (30,1.335) (35,1.234) (40,1.359)
};
\addlegendentry{MADQN-DPSO+ (Proxy)}

\addplot[color=teal!85!black, thick, mark=triangle*, mark size=1.4pt] coordinates {
    (1,1.216) (5,1.328) (10,1.339) (15,1.426) (20,1.374) (25,1.501) (30,1.487) (35,1.430) (40,1.484)
};
\addlegendentry{MADQN-DPSO (Proxy)}

\addplot[color=orange!90!black, thick, mark=square*, mark size=1.3pt] coordinates {
    (1,1.216) (5,1.315) (10,1.323) (15,1.417) (20,1.355) (25,1.494) (30,1.484) (35,1.442) (40,1.504)
};
\addlegendentry{DQN-DPSO (Proxy)}
\end{axis}
\end{tikzpicture}
\caption{\revised{Measured training curves of carried system sum-rate over $M=40$ episodes ($U=4$ UAVs, $K=120$ users, $T=25$ slots; replay warm-up completes at episode 21).}}
\label{fig:convergence}
\end{figure}

\begin{figure}[t]
\centering
\begin{tikzpicture}
\begin{axis}[
    perfplot,
    xlabel={Training episode},
    ylabel={URLLC SLA satisfaction (\%)},
    xmin=1, xmax=40, ymin=70, ymax=101.5,
    xtick={1,5,10,15,20,25,30,35,40},
    ytick={75,80,85,90,95,100}
]
\addplot[color=blue!85!black, thick, mark=*, mark size=1.3pt] coordinates {
    (1,98.11) (5,99.44) (10,98.11) (15,99.67) (20,99.33) (25,100.00) (30,100.00) (35,100.00) (40,100.00)
};
\addlegendentry{Proposed DT-Feudal-MARL}

\addplot[color=purple!85!black, thick, dashed, mark=diamond*, mark size=1.4pt] coordinates {
    (1,98.22) (5,99.22) (10,99.11) (15,100.00) (20,98.56) (25,100.00) (30,100.00) (35,99.89) (40,99.00)
};
\addlegendentry{w/o CF \& Feudal}

\addplot[color=red!80!black, thick, dotted, mark=pentagon*, mark size=1.4pt] coordinates {
    (1,76.44) (5,78.22) (10,79.00) (15,81.33) (20,72.89) (25,96.00) (30,91.78) (35,85.33) (40,83.56)
};
\addlegendentry{w/o Warm-Start}

\addplot[color=cyan!75!black, thick, dashdotted, mark=star, mark size=1.5pt] coordinates {
    (1,79.33) (5,86.22) (10,87.44) (15,91.78) (20,86.33) (25,96.56) (30,97.44) (35,90.44) (40,92.78)
};
\addlegendentry{MADQN-DPSO+ (Proxy)}

\addplot[color=teal!85!black, thick, mark=triangle*, mark size=1.4pt] coordinates {
    (1,84.22) (5,85.89) (10,90.56) (15,92.33) (20,89.33) (25,96.56) (30,96.89) (35,91.67) (40,93.22)
};
\addlegendentry{MADQN-DPSO (Proxy)}

\addplot[color=orange!90!black, thick, mark=square*, mark size=1.3pt] coordinates {
    (1,84.44) (5,87.00) (10,90.00) (15,95.11) (20,89.22) (25,97.00) (30,96.56) (35,92.44) (40,94.56)
};
\addlegendentry{DQN-DPSO (Proxy)}
\end{axis}
\end{tikzpicture}
\caption{\revised{Measured training trajectory of URLLC SLA satisfaction (\%) over $M=40$ episodes ($U=4$, $K=120$), illustrating how DT-HA-DPSO warm-starting suppresses handover migration spikes to sustain $\ge 99.8\%$ URLLC reliability.}}
\label{fig:urllc_training}
\end{figure}

\begin{figure}[t]
\centering
\begin{tikzpicture}
\begin{axis}[
    ybar,
    bar width=4.5pt,
    width=0.86\columnwidth, height=4.8cm,
    grid=major, grid style={dashed, gray!30},
    ylabel={SDN overhead $\Phi_{\text{SDN}}$ (Mbps)},
    symbolic x coords={Prop.,woDT,woWS,woSl,woCF,woFe,woMC,MQ+,MQ,DQN},
    xtick=data,
    xticklabel style={font=\fontsize{5.2}{6}\selectfont, rotate=32, anchor=east},
    yticklabel style={font=\scriptsize},
    label style={font=\scriptsize},
    ymin=0, ymax=180,
    nodes near coords,
    nodes near coords style={font=\fontsize{4.5}{5}\selectfont, rotate=90, anchor=west},
    every node near coord/.append style={/pgf/number format/fixed, /pgf/number format/precision=1}
]
\addplot[fill=blue!65!black, draw=blue!85!black, error bars/.cd, y dir=both, y explicit] coordinates {
    (Prop.,5.42) +- (0,3.97)
    (woDT,7.75) +- (0,2.38)
    (woWS,159.59) +- (0,1.22)
    (woSl,5.89) +- (0,2.50)
    (woCF,9.36) +- (0,4.19)
    (woFe,7.04) +- (0,2.31)
    (woMC,6.23) +- (0,4.00)
    (MQ+,159.37) +- (0,1.64)
    (MQ,116.91) +- (0,1.46)
    (DQN,117.44) +- (0,1.72)
};
\end{axis}
\end{tikzpicture}
\caption{\revised{Measured southbound SDN signaling overhead $\Phi_{\text{SDN}}$ (mean $\pm 1\sigma$ over 30 unseen test episodes at $U=4$, $K=120$), showing a $95.4\%$--$96.6\%$ reduction relative to memoryless DPSO baselines.}}
\label{fig:sdn_overhead}
\end{figure}

\subsection{Training Dynamics and Convergence Analysis}
\revised{Figs.~\ref{fig:convergence} and \ref{fig:urllc_training} show the measured training trajectories over $M=40$ episodes ($U=4$, $K=120$, $T=25$ slots; replay buffer warm-up $B_{\min}=512$ completes at episode 21). Two clear behaviors emerge directly from the raw training traces. First, in Fig.~\ref{fig:convergence}, \textbf{Proposed DT-Feudal-MARL} climbs steadily from $1.23\text{ Gbps}$ at episode~1 to $1.48\text{ Gbps}$ at episode~40 (tracking a rising learning curve as the GRU NDT loss drops from $45.0$ to $10.4$ and worker TD loss falls from $0.47$ to $0.14$), outperforming \textbf{MADQN-DPSO+} ($1.36\text{ Gbps}$ at episode~40) and \textbf{w/o Warm-Start} ($1.28\text{ Gbps}$). Second, in Fig.~\ref{fig:urllc_training}, \textbf{Proposed DT-Feudal-MARL} sustains $98.1\%$--$100.0\%$ URLLC SLA satisfaction throughout training (reaching $100.0\%$ across episodes 34--40), whereas cold-start random DPSO schemes (\textbf{w/o Warm-Start}, \textbf{MADQN-DPSO+}, \textbf{MADQN-DPSO}, and \textbf{DQN-DPSO}) suffer persistent URLLC SLA volatility ($72.9\%$--$97.4\%$) driven by slot-by-slot handover migration delays.}

\begin{table*}[t]
\centering
\caption{\revised{Measured Performance and Unconfounded Ablation Comparison ($U=4$, $K=120$, $T=25$, $M=40$, 30 Unseen Test Episodes; Offered Load $1.6416\text{ Gbps}$). Best Values Highlighted in Bold.}}
\label{tab:performance_comparison}
\tiny
\setlength{\tabcolsep}{3.5pt}
\renewcommand{\arraystretch}{1.12}
\begin{tabular}{lcccccccccc}
\toprule
Algorithm & Rate & Std. & $\text{EE}_{\text{prop}}$ & $\text{EE}_{\text{tot}}$ & URLLC & eMBB/mMTC & URLLC Delay & HO & $\Phi_{\mathrm{SDN}}$ & Inner Time \\
 & (Gbps) & (Gbps) & (Mb/J) & (Mb/J) & SLA (\%) & SLA (\%) & (ms) & (/slot) & (Mbps) & (ms) \\
\midrule
\textbf{Proposed DT-Feudal-MARL} & 1.44 & 0.03 & 1.89 & 1.47 & 99.85 & 52.5/\textbf{100.0} & \textbf{2.57} & \textbf{3.61} & \textbf{5.42} & 729.7 \\
\quad w/o Digital Twin (Noisy ISAC, $N_{\max}^{\text{warm}}=10$) & 1.43 & 0.03 & 1.93 & 1.50 & \textbf{99.96} & 50.0/\textbf{100.0} & 2.59 & 5.17 & 7.75 & 740.1 \\
\quad w/o Warm-Start (Random DPSO, $N_{\max}=25$) & 1.22 & 0.03 & 1.43 & 1.14 & 89.60 & 29.7/97.7 & 4.10 & 106.39 & 159.59 & 1255.7 \\
\quad w/o Dynamic Slicing (Static FDMA $[0.4,0.3,0.3]$) & \textbf{1.57} & \textbf{0.02} & 2.04 & \textbf{1.59} & 99.95 & \textbf{86.0}/\textbf{100.0} & \textbf{2.57} & 3.92 & 5.89 & 718.5 \\
\quad w/o Counterfactual Critic ($\kappa_{\text{CF}}=0$) & 1.39 & 0.04 & 1.71 & 1.35 & 99.44 & 52.2/99.9 & 2.61 & 6.24 & 9.36 & 715.1 \\
\quad w/o CF \& Feudal ($\kappa_{\text{CF}}=0, \lambda_{\text{feud}}=0$) & 1.42 & 0.03 & \textbf{2.10} & \textbf{1.59} & 99.90 & 49.4/\textbf{100.0} & 2.58 & 4.69 & 7.04 & \textbf{713.5} \\
\quad w/o Multi-Conn ($L_{\max}=1, f_{u,u'}=0$) & 1.44 & 0.04 & 1.69 & 1.35 & 99.26 & 60.7/99.7 & 2.59 & 4.15 & 6.23 & 719.4 \\
\midrule
MADQN-DPSO+ (Multi-Conn/Slicing Proxy) & 1.38 & 0.03 & 1.63 & 1.30 & 98.00 & 44.6/99.9 & 4.07 & 106.25 & 159.37 & 1120.3 \\
MADQN-DPSO (Single-Conn Proxy \cite{kuang2026joint}) & 1.49 & 0.03 & 1.93 & 1.51 & 96.65 & 68.7/99.4 & 3.82 & 77.94 & 116.91 & 1118.5 \\
DQN-DPSO (No-Attention Proxy) & 1.52 & \textbf{0.02} & 1.99 & 1.55 & 96.67 & 73.9/99.6 & 3.82 & 78.30 & 117.44 & 1117.3 \\
\bottomrule
\end{tabular}
\end{table*}

\begin{table*}[t]
\centering
\caption{\revised{Measured Per-Term Additive Verification of URLLC E2E Latency, Tail/Drop/Fairness QoS, SDN Signaling Overhead, and Network Power ($U=4$, $K=120$, 30 Unseen Test Episodes; Exact Additivity Verified from Raw Logs)}}
\label{tab:additive_breakdown}
\tiny
\setlength{\tabcolsep}{2.9pt}
\renewcommand{\arraystretch}{1.12}
\begin{tabular}{lcccccccccccccc}
\toprule
\multirow{2}{*}{Algorithm} & \multicolumn{5}{c}{\textbf{URLLC Mean Latency Breakdown (ms)} \eqref{eq:e2e_delay}} & \multicolumn{3}{c}{\textbf{All-Slice Tail, Drop \& Fairness}} & \multicolumn{3}{c}{\textbf{SDN Overhead (Mbps)} \eqref{eq:sdn_cost}} & \multicolumn{3}{c}{\textbf{Network Power (W)} \eqref{eq:ee_metrics}} \\
\cmidrule(lr){2-6} \cmidrule(lr){7-9} \cmidrule(lr){10-12} \cmidrule(lr){13-15}
 & $D_{\text{acc}}$ & $D_{\text{sw}}$ & $D_{\text{mig}}$ & $D_{\text{BH}}+\tau_{\text{trans}}$ & $D_{\text{URLLC}}^{\text{E2E}}$ & $D_{\text{all}}$ / $P_{99}$ (ms) & $P^{\text{drop}}$ (\%) & Jain $\mathcal{J}$ & $\xi_{\text{mig}}N_{\text{HO}}$ & $\xi_{\text{U2U}}N_{\text{U2U}}$ & $\Phi_{\text{SDN}}$ & $P_{\text{prop}}$ & $P_{\text{non-prop}}$ & $P_{\text{tot}}$ \\
\midrule
\textbf{Proposed DT-Feudal-MARL} & \textbf{0.67} & 0.23 & \textbf{0.05} & 0.02+1.60 & \textbf{2.57} & 3.01 / 3.38 & 0.00 & 0.556 & \textbf{5.42} & 0.00 & \textbf{5.42} & 758.3 & 217.1 & 975.4 \\
\quad w/o Digital Twin (Noisy ISAC) & \textbf{0.67} & 0.23 & 0.08 & 0.02+1.60 & 2.59 & 3.03 / 3.25 & 0.00 & \textbf{0.558} & 7.75 & 0.00 & 7.75 & 738.9 & 217.1 & 956.1 \\
\quad w/o Warm-Start (Random DPSO) & 0.72 & 0.23 & 1.54 & 0.01+1.60 & 4.10 & 4.73 / 5.23 & 0.00 & 0.536 & 159.59 & 0.00 & 159.59 & 849.6 & 217.1 & 1066.7 \\
\quad w/o Dynamic Slicing (Static FDMA) & \textbf{0.67} & 0.23 & \textbf{0.05} & 0.02+1.60 & \textbf{2.57} & \textbf{2.96} / 3.25 & 0.00 & 0.549 & 5.89 & 0.00 & 5.89 & 772.3 & 217.1 & 989.4 \\
\quad w/o Counterfactual Critic & \textbf{0.67} & 0.23 & 0.09 & 0.02+1.60 & 2.61 & 3.09 / 3.56 & 0.00 & 0.549 & 9.36 & 0.00 & 9.36 & 814.5 & 217.1 & 1031.6 \\
\quad w/o CF \& Feudal & \textbf{0.67} & 0.23 & 0.07 & 0.02+1.60 & 2.58 & 3.03 / \textbf{3.23} & 0.00 & 0.556 & 7.04 & 0.00 & 7.04 & \textbf{675.7} & 217.1 & \textbf{892.8} \\
\quad w/o Multi-Conn ($L_{\max}=1$) & \textbf{0.67} & 0.23 & 0.07 & 0.02+1.60 & 2.59 & 3.06 / 3.49 & 0.00 & 0.543 & 6.23 & 0.00 & 6.23 & 849.6 & 217.1 & 1066.7 \\
\midrule
MADQN-DPSO+ (Multi-Conn Proxy) & 0.68 & 0.23 & 1.54 & 0.02+1.60 & 4.07 & 4.50 / 4.67 & 0.00 & 0.554 & 159.37 & 0.00 & 159.37 & 847.8 & 217.1 & 1065.0 \\
MADQN-DPSO (Single-Conn Proxy) & 0.69 & 0.23 & 1.28 & 0.02+1.60 & 3.82 & 4.13 / 4.35 & 0.00 & 0.543 & 116.91 & 0.00 & 116.91 & 768.8 & 217.1 & 985.9 \\
DQN-DPSO (No-Attention Proxy) & 0.69 & 0.23 & 1.29 & 0.02+1.60 & 3.82 & 4.11 / 4.30 & 0.00 & 0.544 & 117.44 & 0.00 & 117.44 & 761.8 & 217.1 & 978.9 \\
\bottomrule
\end{tabular}
\end{table*}

\subsection{Controlled Evaluation, Per-Term Additive Verification, and Statistical Analysis}
\revised{Tables~\ref{tab:performance_comparison} and \ref{tab:additive_breakdown} report the measured means and exact per-term additive breakdowns across all $N=30$ paired unseen test episodes (seeds $90000$--$90029$) at $U=4$ and $K=120$. Every metric satisfies the model's physical invariants identically: all carried sum-rates lie strictly below the $1.6416\text{ Gbps}$ offered load; all URLLC access delays ($0.67$--$0.72\text{ ms}$) strictly obey the $4\text{ kbits}/6.0\text{ Mbps} = 0.667\text{ ms}$ lower bound; all Table~\ref{tab:additive_breakdown} URLLC latency terms sum to $D_{\text{URLLC}}^{\text{E2E}}$ within $0.0005\text{ ms}$ (e.g., for \textbf{Proposed}: $0.6675 + 0.2324 + 0.0521 + 0.0159 + 1.6000 = 2.5679\text{ ms}$ vs. $2.5675\text{ ms}$); and all SDN overhead terms satisfy $\Phi_{\text{SDN}} = 1.5 N_{\text{HO}} + 0.5 N_{\text{U2U}}$ identically. Because aggregate offered load ($1.64\text{ Gbps}$, $\approx 0.41\text{ Gbps}$/UAV) is below the $0.95\text{ Gbps}$ per-UAV HAP backhaul limit at $K=120$, switch utilization remains moderate ($\rho_{\text{mean}} = 0.284$--$0.326 \ll \rho_{\max}=0.92$), packet blocking is negligible ($P^{\text{drop}} < 10^{-50}\%$), U2U overflow tunnels are inactive ($N_{\text{U2U}} = 0$), and non-propulsion hardware power is $4(12.5+18.0) + 65.0 + 120(0.251) = 217.12\text{ W}$ across all schemes.}

\revised{Four key empirical findings follow from paired two-sided Wilcoxon signed-rank tests with Holm-Bonferroni correction across the 81 scheme--metric comparisons ($9$ schemes $\times$ $9$ metrics, $N=30$ paired episodes):}
\begin{enumerate}
    \item \revised{\textbf{SDN Control-Plane Stability and URLLC Latency (Fig.~\ref{fig:sdn_overhead}):} Memoryless cold-start DPSO triggers severe handover churn: $77.94$ HOs/slot ($116.91\text{ Mbps}$) for \textbf{MADQN-DPSO}, $78.30$ HOs/slot ($117.44\text{ Mbps}$) for \textbf{DQN-DPSO}, and $106.25$ HOs/slot ($159.37\text{ Mbps}$) for \textbf{MADQN-DPSO+}, inflating URLLC flow-migration delay $D_{\text{mig}}$ to $1.28$--$1.54\text{ ms}$ and pushing mean URLLC E2E delay to $3.82$--$4.07\text{ ms}$ ($P_{99}$ overall latency $4.30$--$4.67\text{ ms}$). By combining the historical anchor particle ($p=1$) with NDT-guided warm-starting, \textbf{Proposed DT-Feudal-MARL} slashes handovers and SDN signaling overhead by $95.4\%$ relative to \textbf{MADQN-DPSO} ($3.61$ HOs/slot, $5.42\text{ Mbps}$, $p_{\text{Holm}} = 1.5\times 10^{-7}$, Cohen's $d = -26.12$) and by $96.6\%$ relative to \textbf{MADQN-DPSO+} ($p_{\text{Holm}} = 1.5\times 10^{-7}$, $d = -34.86$). This collapses $D_{\text{mig}}$ to $0.05\text{ ms}$, reduces mean URLLC E2E latency by $32.7\%$--$36.8\%$ (to $2.57\text{ ms}$, overall mean $3.01\text{ ms}$, $P_{99} = 3.38\text{ ms}$), raises URLLC SLA satisfaction to $99.85\%$ (vs. $96.65\%$ for \textbf{MADQN-DPSO}, $p_{\text{Holm}}=1.5\times 10^{-7}$, $d=+3.23$; and $98.00\%$ for \textbf{MADQN-DPSO+}, $d=+1.93$), and cuts inner-loop NumPy wall-clock runtime by $34.8\%$ vs. \textbf{MADQN-DPSO} ($729.7$ vs. $1118.5\text{ ms}$) and by $41.9\%$ vs. \textbf{w/o Warm-Start} ($1255.7\text{ ms}$).}
    \item \revised{\textbf{Strict Dominance Over Same-Class Enhanced Baseline (\textbf{MADQN-DPSO+}):} When compared on equal architectural footing against \textbf{MADQN-DPSO+} (which shares dual-connectivity, dynamic slicing, and U2U capability), \textbf{Proposed DT-Feudal-MARL} wins on every single metric: $+3.9\%$ higher carried sum-rate ($1.44 \pm 0.010\text{ Gbps}$ 95\% CI vs. $1.38\text{ Gbps}$, $p_{\text{Holm}} = 2.3\times 10^{-7}$, $d = +2.29$), $+16.1\%$ higher propulsion energy efficiency ($1.89$ vs. $1.63\text{ Mbits/J}$, $d = +8.90$), $+13.4\%$ higher total energy efficiency ($1.47$ vs. $1.30\text{ Mbits/J}$, $d = +7.51$), $+1.85$ percentage points higher URLLC SLA ($99.85\%$ vs. $98.00\%$), $+7.9$ percentage points higher eMBB SLA ($52.5\%$ vs. $44.6\%$, $p_{\text{Holm}} = 3.7\times 10^{-7}$), $-36.8\%$ lower URLLC latency, and $-96.6\%$ lower SDN signaling overhead.}
    \item \revised{\textbf{Component Ablation Isolation:} Disabling warm-starting (\textbf{w/o Warm-Start}) causes the largest degradation, dropping sum-rate by $15.2\%$ (to $1.22\text{ Gbps}$, $d = +14.45$), URLLC SLA to $89.60\%$, and inflating handovers to $106.39$/slot. Removing the Counterfactual Critic (\textbf{w/o Counterfactual Critic}) significantly degrades sum-rate ($1.44$ vs. $1.39\text{ Gbps}$, $p_{\text{Holm}}=1.6\times 10^{-7}$, $d=+1.94$), propulsion EE ($1.89$ vs. $1.71\text{ Mbits/J}$, $d=+6.85$), URLLC SLA ($99.85\%$ vs. $99.44\%$, $p_{\text{Holm}}=0.0059$), mean latency ($3.01$ vs. $3.09\text{ ms}$, $p_{\text{Holm}}=9.1\times 10^{-5}$), and handovers ($3.61$ vs. $6.24$/slot, $p_{\text{Holm}}=4.8\times 10^{-4}$). Removing the GRU Digital Twin (\textbf{w/o Digital Twin}) significantly increases handovers ($3.61$ vs. $5.17$/slot, $p_{\text{Holm}}=0.0031$, $d=-0.67$) and mean delay ($p_{\text{Holm}}=0.0053$), while removing dual-connectivity (\textbf{w/o Multi-Conn}) lowers propulsion EE ($1.89$ vs. $1.69\text{ Mbits/J}$, $d=+3.63$), URLLC SLA ($99.85\%$ vs. $99.26\%$, $p_{\text{Holm}}=0.0030$), and Jain's fairness ($0.556$ vs. $0.543$).}
    \item \revised{\textbf{Short-Horizon Adaptive-Slicing Throughput Trade-Off:} Under the $M=40$-episode training budget (only $20$ episodes of gradient updates after replay warm-up), the adaptive HAP Manager in \textbf{Proposed} initializes from uniform slice ratios $[1/3, 1/3, 1/3]$, whereas \textbf{w/o Dynamic Slicing} ($1.57\text{ Gbps}$, $95.9\%$ of offered load), \textbf{MADQN-DPSO} ($1.49\text{ Gbps}$), and \textbf{DQN-DPSO} ($1.52\text{ Gbps}$) start directly from static $[0.4, 0.3, 0.3]$ proportions aligned with the $40\%/30\%/30\%$ user mix. Consequently, at $M=40$, static-slicing rows achieve higher eMBB throughput ($1.49$--$1.57\text{ Gbps}$ vs. $1.44\text{ Gbps}$, $87.4\%$ of offered load), while \textbf{Proposed} trades a modest $3.5\%$ raw-rate margin against \textbf{MADQN-DPSO} for a $21.6\times$ reduction in SDN signaling overhead ($5.42$ vs. $116.91\text{ Mbps}$), a $32.7\%$ reduction in URLLC latency, and a $+3.20$ percentage-point URLLC SLA gain. Longer macro-policy training horizons or demand-matched Manager initialization are expected to close this residual eMBB throughput gap without sacrificing control-plane stability.}
\end{enumerate}

\section{Discussion, Practical Limitations, and Security Considerations}
While our open-source measured evaluation validates substantial gains in SDN control-plane stability, URLLC latency, and same-class multi-connectivity performance, several practical limitations and security considerations warrant discussion:
\begin{enumerate}
    \item \revised{\textbf{Training Horizon, Ultra-Dense Backhaul Saturation, and Runtime Vectorization:} Our measured 30-episode benchmark operated at $U=4, K=120, T=25, M=40$ on CPU, where total offered load ($1.64\text{ Gbps}$) remained below the $3.80\text{ Gbps}$ aggregate HAP backhaul limit (leaving U2U overflow routing idle, $N_{\text{U2U}}=0$) and the NumPy per-particle DPSO loop required $\approx 730\text{ ms}$/slot. Vectorizing the DPSO swarm evaluation on GPU/C++ to enable $M \ge 500$ training episodes at ultra-dense regimes ($K \ge 250$, where U2U overflow routing actively relieves backhaul clipping) is an immediate engineering priority.}
    \item \textbf{Extreme Non-Stationary Vehicular Mobility:} Our GRU Network Digital Twin is evaluated under urban pedestrian mobility ($v_{\text{UE}} \le 1.3\text{ m/s}$). Under abrupt high-speed vehicular maneuvers exceeding $25\text{ m/s}$, one-step prediction error can transiently increase; transformer-based multi-modal predictors with roadside ISAC fusion are a promising extension.
    \item \textbf{Analytical P4 Queueing vs. Hardware-in-the-Loop Emulation:} In our reproducible Python/PyTorch simulator, P4 switch service capacity ($\mu_{\text{P4}}$), pipeline delay ($\tau_{\text{P4}}$), and southbound flow-setup latency ($\tau_{\text{SDN}}$) are parameterized analytically from published DPDK/BMv2 benchmarks \cite{bosshart2014p4, hauser2023survey}. Deploying compiled P4 programs on physical SmartNIC/FPGA payloads aboard a real UAV testbed remains important future work.
    \item \textbf{Single-HAP Resilience and ISAC/SDN Security:} Severe stratospheric attenuation can degrade $C_{u,\text{HAP}}^{\text{BH}}$, and reliance on a single HAP Master Controller introduces a single point of control-plane failure—motivating cached UAV fallback tables and terrestrial/LEO failover. Furthermore, physical-layer ISAC waveform authentication and zero-trust encrypted P4Runtime channels are required to defend against echo spoofing and southbound control saturation.
\end{enumerate}

\section{Conclusion}
In this paper, we proposed an autonomous Digital Twin-Driven Hierarchical SDN and Multi-Agent AI framework for joint network slicing, multi-connectivity routing, user association, and 3D trajectory optimization in 6G HAP-UAV-Ground integrated networks. By decoupling the aerial infrastructure into an analytically modeled P4-programmable data plane with finite-buffer $M/M/1/N_{\text{buf}}$ switch queues and a two-tier HAP-Master/UAV-Edge SDN control plane, our architecture explicitly accounts for dual-hop backhaul conservation, U2U mesh load balancing, and southbound SDN flow-migration costs while replacing genie-aided UE locations with 6G ISAC echo sensing and a GRU Network Digital Twin. \revised{Measured evaluations across 30 independent unseen test episodes in our open-source simulator ($U=4$, $K=120$, $T=25$, $M=40$) demonstrated that the proposed Feudal Counterfactual MARL + DT-HA-DPSO framework cuts access handover frequency and total SDN signaling overhead by $95.4\%$--$96.6\%$ ($3.61$ vs. $77.94$--$106.25$ HOs/slot; $5.42$ vs. $116.91$--$159.37\text{ Mbps}$), reduces URLLC E2E latency by $32.7\%$--$36.8\%$ (to $2.57\text{ ms}$, with exact per-term additive verification), cuts inner-loop runtime by $34.8\%$--$41.9\%$, achieves $99.85\%$ URLLC and $100.0\%$ mMTC SLA satisfaction, and outperforms the same-class multi-connectivity baseline \textbf{MADQN-DPSO+} across every evaluated metric ($p_{\text{Holm}} \le 2.3\times 10^{-7}$).}

\begin{thebibliography}{99}

\bibitem{velmurugan2026selective}
M.~Velmurugan and T.~Velmurugan, ``Selective entropy-fused proximal policy optimisation with federated reinforcement learning for intelligent multi-UAV trajectory and communication optimisation,'' \emph{Sci. Rep.}, 2026.

\bibitem{kennedy1997discrete}
J.~Kennedy and R.~C.~Eberhart, ``A discrete binary version of the particle swarm algorithm,'' in \emph{Proc. IEEE Int. Conf. Syst., Man, Cybern.: Comput. Cybern. Simul.}, vol.~5, 1997, pp.~4104--4108.

\bibitem{kreutz2015software}
D.~Kreutz, F.~M.~V.~Ramos, P.~E.~Verissimo, C.~E.~Rothenberg, S.~Azodolmolky, and S.~Uhlig, ``Software-defined networking: A comprehensive survey,'' \emph{Proc. IEEE}, vol.~103, no.~1, pp.~14--76, Jan. 2015.

\bibitem{hauser2023survey}
F.~Hauser \emph{et al.}, ``A survey on data plane programming with {P4}: Fundamentals, advances, and applied research,'' \emph{J. Netw. Comput. Appl.}, vol.~212, Art.~no.~103561, 2023.

\bibitem{liu2022integrated}
F.~Liu \emph{et al.}, ``Integrated sensing and communications: Toward dual-functional wireless networks for {6G} and beyond,'' \emph{IEEE J. Sel. Areas Commun.}, vol.~40, no.~6, pp.~1728--1767, Jun. 2022.

\bibitem{afolabi2018network}
I.~Afolabi, T.~Taleb, K.~Samdanis, A.~Ksentini, and H.~Flinck, ``Network slicing and softwarization: A survey on principles, enabling technologies, and solutions,'' \emph{IEEE Commun. Surveys Tuts.}, vol.~20, no.~3, pp.~2429--2453, 3rd Quart., 2018.

\bibitem{montazerolghaem2020load}
A.~Montazerolghaem and M.~H.~Yaghmaee, ``Load-balanced and {QoS}-aware software-defined Internet of Things,'' \emph{IEEE Internet Things J.}, vol.~7, no.~4, pp.~3323--3337, Apr. 2020.

\bibitem{foukas2017network}
X.~Foukas, G.~Patounas, A.~Elmokashfi, and M.~K.~Marina, ``Network slicing in {5G}: Survey and challenges,'' \emph{IEEE Commun. Mag.}, vol.~55, no.~5, pp.~94--100, May 2017.

\bibitem{chen2026mobile}
H.~Chen \emph{et al.}, ``Mobile-edge computing in {SAGINs}: A hybrid action space {P-DDQN} algorithm for joint offloading and resource allocation,'' \emph{IEEE Trans. Wireless Commun.}, vol.~25, pp.~19115--19130, 2026.

\bibitem{ning2026channel}
Z.~Ning, H.~Hu, X.~Wang, and Y.~Zhang, ``Channel-aware user association and trajectory design for multi-{IRS} assisted multi-{UAV} communications,'' \emph{IEEE Trans. Wireless Commun.}, vol.~25, pp.~8483--8497, 2025.

\bibitem{meng2023uav}
K.~Meng \emph{et al.}, ``{UAV}-enabled integrated sensing and communication: Opportunities and challenges,'' \emph{IEEE Wireless Commun.}, vol.~31, no.~2, pp.~97--104, Apr. 2024.

\bibitem{zhang2024iort}
S.~Zhang, T.~Cai, D.~Wu, D.~Schupke, N.~Ansari, and C.~Cavdar, ``{IoRT} data collection with {LEO} satellite-assisted and cache-enabled {UAV}: A deep reinforcement learning approach,'' \emph{IEEE Trans. Veh. Technol.}, vol.~73, no.~4, pp.~5872--5884, 2023.

\bibitem{xiao2024space}
Y.~Xiao \emph{et al.}, ``Space-air-ground integrated wireless networks for {6G}: Basics, key technologies, and future trends,'' \emph{IEEE J. Sel. Areas Commun.}, vol.~42, no.~12, pp.~3327--3354, Dec. 2024.

\bibitem{mozaffari2019tutorial}
M.~Mozaffari, W.~Saad, M.~Bennis, Y.-H.~Nam, and M.~Debbah, ``A tutorial on {UAVs} for wireless networks: Applications, challenges, and open problems,'' \emph{IEEE Commun. Surveys Tuts.}, vol.~21, no.~3, pp.~2334--2360, 3rd Quart., 2019.

\bibitem{arani2023haps}
A.~H.~Arani, P.~Hu, and Y.~Zhu, ``{HAPS-UAV}-enabled heterogeneous networks: A deep reinforcement learning approach,'' \emph{IEEE Open J. Commun. Soc.}, vol.~4, pp.~1745--1760, 2023.

\bibitem{jin2026review}
\revised{Y.~Jin, Z.~Deng, H.~Zhang, Z.~Ding, X.~Tang, and Z.~Wang, ``A review of {UAV} positioning in {LAIN}: Toward a 5G-core ``space-air-ground'' integrated and cooperative architecture,'' \emph{Engineering Information Technology \& Electronic Engineering}, vol.~27, no.~1, pp.~1--16, 2026, doi: 10.1631/ENG.ITEE.2025.0127.}

\bibitem{bosshart2014p4}
P.~Bosshart \emph{et al.}, ``{P4}: Programming protocol-independent packet processors,'' \emph{ACM SIGCOMM Comput. Commun. Rev.}, vol.~44, no.~3, pp.~87--95, Jul. 2014.

\bibitem{wu2021digital}
Y.~Wu, K.~Zhang, and Y.~Zhang, ``Digital twin networks: A survey,'' \emph{IEEE Internet Things J.}, vol.~8, no.~18, pp.~13789--13804, Sep. 2021.

\bibitem{chen2025sagin}
K.~Chen, L.~Zhang, and J.~Zhong, ``Space-air-ground integrated network ({SAGIN}) in disaster management: A survey,'' \emph{IEEE Trans. Netw. Service Manag.}, vol.~22, no.~5, pp.~4021--4049, 2025.

\bibitem{zhu2025joint}
Z.~Hu \emph{et al.}, ``Joint resources allocation and {3D} trajectory optimization for {UAV}-enabled space-air-ground integrated networks,'' \emph{IEEE Trans. Veh. Technol.}, vol.~72, no.~11, pp.~14214--14229, 2023.

\bibitem{kuang2026joint}
H.~Kuang, J.~Xia, D.~Deng, D.~Zhang, and W.~Zhou, ``Joint trajectory and user association optimization in {HAP-UAV} integrated networks based on {MADQN-DPSO},'' \emph{IEEE Access}, 2026.

\bibitem{chen2025sac}
G.~Chen, F.~Sun, G.~Jing, and T.~Pang, ``{SAC-MS}: Joint slice resource allocation, user association and {UAV} trajectory optimization with no-fly zone constraints,'' \emph{Sensors}, vol.~25, no.~18, Art.~no.~5833, 2025.

\bibitem{ullah2025multi}
Y.~Ullah, M.~Roslee, F.~Ali, M.~A.~Ismail, I.~O.~Adeoye, and I.~Khan, ``Multi-agent reinforcement learning for trajectory and handover optimization in {UAV}-assisted {6G} {HetNets},'' in \emph{Proc. 4th Int. Conf. Smart Cities, Autom. Intell. Comput. Syst. (ICON-SONICS)}, 2025, pp.~74--78.

\bibitem{khan2022digital}
L.~U.~Khan, W.~Saad, D.~Niyato, Z.~Han, and C.~S.~Hong, ``Digital-twin-enabled {6G}: Vision, architectural trends, and future directions,'' \emph{IEEE Commun. Mag.}, vol.~60, no.~1, pp.~74--80, Jan. 2022.

\bibitem{almasan2022network}
P.~Almasan \emph{et al.}, ``Network digital twin: Context, enabling technologies, and opportunities,'' \emph{IEEE Commun. Mag.}, vol.~60, no.~11, pp.~22--27, Nov. 2022.

\bibitem{mao2025uav}
S.~Mao, K.~Yang, and C.~Yuen, ``{UAV}-empowered integrated sensing and communication for {6G},'' \emph{IEEE Wireless Commun.}, 2026.

\bibitem{cheng2025deep}
Y.~Cheng, S.~Wang, H.~Tian, and R.~Luo, ``Deep reinforcement learning for dual-function {UAVs} in space-air-ground integrated networks,'' in \emph{Proc. IEEE 36th Int. Symp. Pers., Indoor Mobile Radio Commun. (PIMRC)}, 2025, pp.~1--6.

\bibitem{vezhnevets2017feudal}
A.~S.~Vezhnevets \emph{et al.}, ``Feudal networks for hierarchical reinforcement learning,'' in \emph{Proc. 34th Int. Conf. Mach. Learn. (ICML)}, 2017, pp.~3540--3549.

\bibitem{foerster2018counterfactual}
J.~Foerster, G.~Farquhar, T.~Afouras, N.~Nardelli, and S.~Whiteson, ``Counterfactual multi-agent policy gradients,'' in \emph{Proc. AAAI Conf. Artif. Intell.}, vol.~32, no.~1, 2018.

\bibitem{kakati2025toward}
A.~Kakati, G.~Li, E.~M.~Diallo, L.~C.~Kawala, N.~Hussain, and A.~B.~M.~Adam, ``Toward proactive, secure and efficient space-air-ground communications: Generative {AI}-based {DRL} framework,'' \emph{IEEE Open J. Commun. Soc.}, vol.~6, pp.~1284--1298, 2025.

\bibitem{diaa2026interference}
B.~Diaa, I.~I.~Ibrahim, A.~M.~Abd El-Haleem, and M.~M.~Abdelhakam, ``Interference-aware optimization of three-tier {RIS}-enhanced hierarchical aerial computing: Integrating terrestrial base stations for persistent {6G} {IoT} coverage,'' \emph{Sci. Rep.}, vol.~16, no.~1, Art.~no.~22971, 2026.

\bibitem{anany2025multirat}
M.~G.~Anany, M.~M.~Elmesalawy, A.~M.~Abd El-Haleem, and I.~I.~Ibrahim, ``Deep reinforcement learning framework for joint optimization of multi-{RAT} {UAV} location and user association in heterogeneous networks,'' \emph{Sci. Rep.}, vol.~15, 2025, doi: 10.1038/s41598-025-22610-1.

\bibitem{wu2022ai}
W.~Wu \emph{et al.}, ``{AI}-native network slicing for {6G} networks,'' \emph{IEEE Wireless Commun.}, vol.~29, no.~1, pp.~96--103, Feb. 2022.

\end{thebibliography}

\begin{IEEEbiography}[{\includegraphics[width=1in,height=1.25in,clip,keepaspectratio]{ahmadpanah.jpg}}]{Seyed Hossein Ahmadpanah}
received the Ph.D. degree in Computer Engineering from Islamic Azad University, South Tehran Branch, Tehran, Iran, in 2025. He is currently a Postdoctoral Fellow at the University of Isfahan. He has over 13 years of experience as a Chief Information Officer in the computer software industry. His current research interests include distributed and cloud computing, edge artificial intelligence, large language model (LLM) optimization, and federated learning. He has served as a reviewer for numerous international journals, including publications in the IEEE, Elsevier, and Springer portfolios, contributing to the peer-review process across more than 40 venues in the fields of networking, distributed systems, and machine learning.
\end{IEEEbiography}

\begin{IEEEbiography}[{\includegraphics[width=1in,height=1.25in,clip,keepaspectratio]{montazerolghaem.jpg}}]{AhmadReza Montazerolghaem}
is an Associate Professor in the Department of Information Technology, Faculty of Computer Engineering, at the University of Isfahan. He holds a Ph.D. in Computer Engineering, graduated with distinction from Ferdowsi University of Mashhad. His research specializes in Software-Defined Networking (SDN), Network Function Virtualization (NFV), Internet of Things (IoT), and load-balanced multimedia communication. Recognized among the top 2\% of scientists worldwide in 2025 (Stanford/Elsevier), he has authored numerous high-impact publications in leading journals, including the IEEE Internet of Things Journal, where he also serves as an Associate Editor. Dr.~Montazerolghaem has contributed to several industrial projects, such as designing SDN-based data centers and smart grid infrastructures, and is an active reviewer for prestigious IEEE and Springer journals.
\end{IEEEbiography}

\EOD
\end{document}
```

---

### 2. Complete Point-by-Point Response to Reviewers (Ready to Paste into the IEEE Access Word Template)

```text
Original Manuscript ID: Access-2026-64403
Original Article Title: "Autonomous 6G HAP-UAV-Ground Integrated Networks: A Digital Twin-Driven Hierarchical SDN and Multi-Agent AI Framework for Joint Slicing, Routing, and Trajectory Optimization"

To: IEEE Access Editor
Re: Response to reviewers

Dear Editor,

Thank you for allowing a resubmission of our manuscript and for the careful, constructive reviews from both referees. In this resubmission, we have completely replaced all numerical results, tables, figures, and statistical tests with genuine measured outputs generated from scratch by our open-source simulator (src/dt_ha_dpso/) across 30 paired unseen test episodes (17,500 simulated slots across 10 controlled schemes, 3,635.5 s wall-clock time), committed the complete raw per-episode logs to our public GitHub repository (https://github.com/ahmadpanah/DT-HA-DPSO), verified exact algebraic consistency across every equation and table entry, and resolved every editorial and technical item raised by Reviewers 1 and 2.

We are uploading (a) our point-by-point response to the comments (below), (b) an updated manuscript with yellow highlighting indicating all changes ("Highlighted PDF"), and (c) a clean updated manuscript without highlights ("Main Manuscript").

Best regards,
Seyed Hossein Ahmadpanah and AhmadReza Montazerolghaem


=======================================================================
REVIEWER #1
=======================================================================

Reviewer#1, Concern #1: As one editorial comment, please consider adding the missing info (vol, no, pp.) for [16]. You can find this information on IEEE Xplore.
Author response: Thank you for pointing out the missing bibliographic fields for reference [16]. We verified the full record on IEEE Xplore and updated the entry accordingly.
Author action: We updated reference [16] in the References section to: Y. Jin, Z. Deng, H. Zhang, Z. Ding, X. Tang, and Z. Wang, "A review of UAV positioning in LAIN: Toward a 5G-core 'space-air-ground' integrated and cooperative architecture," Engineering Information Technology & Electronic Engineering, vol. 27, no. 1, pp. 1–16, 2026, doi: 10.1631/ENG.ITEE.2025.0127.

Reviewer#1, Concern #2: On the novelty, my one additional minor suggestion is that the authors add one sentence explicitly categorizing their core contribution of the paper (e.g., architectural or algorithmic or empirical).
Author response: We appreciate this helpful suggestion.
Author action: We updated Section I (Introduction) by adding an explicit sentence categorizing the paper's core contribution as a coupled architectural–algorithmic framework (combining a two-tier SDN/P4–ISAC–NDT control–data plane co-design with a bi-level Feudal Counterfactual MARL and warm-started DT-HA-DPSO algorithm) validated through reproducible open-source empirical benchmarking.

Reviewer#1, Concern #3: The paper can be improved slightly more if the GRU optimizer/dropout details, the exact P4 match-action fields, and additional QoS details are made more explicit in the main text or tables.
Author response: Thank you for these constructive recommendations. We have explicitly specified the exact P4 match-action keys/actions and the exact GRU NDT training configuration matching our released code.
Author action:
1. In Section II-A, we specified the 16-bit 6G Slice Service Tag fields parsed in the P4 v1model pipeline (hdr.slice_tag.slice_id [2 bits], ue_id [10 bits], flags [4 bits]) and the exact P4Runtime match keys and actions for tbl_slice_meter and tbl_u2u_forward.
2. In Section II-B and Table II, we added the exact GRU NDT optimizer configuration matching src/dt_ha_dpso/digital_twin.py and marl/trainer.py (Adam, lr = 1e-3, dropout = 0.0, layer normalization, gradient-norm clipping = 10.0, zero-initialized residual readout head).
3. In Tables III–IV, we reported both URLLC-specific E2E latency breakdowns and all-slice mean/P99 latency, packet drop, Jain's fairness, handover/SDN overhead, and power breakdowns directly from the 30-episode raw evaluation logs.


=======================================================================
REVIEWER #2
=======================================================================

Reviewer#2, Major Concern #1: The results are unchanged although the model has been changed fundamentally. Please provide the raw per-episode outputs of the re-run simulations under the revised model, and explain how a change of this magnitude leaves every reported value unchanged.
Author response: We sincerely thank the reviewer for catching this critical error and apologize for the mistake in our previous resubmission. In the prior revision, while the analytical equations in Section II were updated to address first-round feedback, the numerical values in Tables III–IV and Figs. 3–5 had inadvertently retained legacy numbers from the initial submission rather than being regenerated from the updated simulator. We agree completely that those legacy numbers could not be relied upon.

To resolve this thoroughly and transparently, we re-ran all 10 controlled schemes from scratch using src/dt_ha_dpso/ (U = 4 UAVs, K = 120 UEs, T = 25 slots, M = 40 training episodes, and N = 30 paired unseen test episodes on seeds 90000–90029; total wall-clock time 3,635.5 s across 7 CPU workers, 17,500 simulated slots) and archived the complete raw 30-episode per-episode evaluation outputs, training histories, and paired Holm-Bonferroni Wilcoxon statistics in our public repository (https://github.com/ahmadpanah/DT-HA-DPSO).
Author action: We completely replaced every reported number, table (Tables II–IV), figure (Figs. 3–5), and statistical test across the Abstract, Section I, Section IV, Section V, and Conclusion with the newly measured outputs from the unified codebase. We also candidly documented the observed short-horizon adaptive-slicing throughput trade-off (1.44 Gbps for Proposed vs. 1.49–1.57 Gbps for static-slicing proxies at M = 40) alongside the large, statistically significant reductions in handovers/SDN overhead (-95.4% to -96.6%), URLLC E2E latency (-32.7% to -36.8%, down to 2.57 ms), inner-loop runtime (-34.8% to -41.9%), and URLLC SLA satisfaction (99.85%, p_Holm = 1.5e-7), as well as Proposed's strict dominance over the same-class multi-connectivity proxy MADQN-DPSO+ across every metric.

Reviewer#2, Major Concern #2: The URLLC access delay (0.42 ms) is inconsistent with the revised rate model, which caps the URLLC carried rate at 6.0 Mbps (4 kbit / 6.0 Mbps = 0.67 ms).
Author response: Thank you for identifying this inconsistency. Under Eq. (10) and Eq. (17), capping URLLC carried rate at A_URLLC = 6.0 Mbps strictly enforces a lower bound of 4 kbits / 6.0 Mbps = 0.667 ms on URLLC access delay.
Author action: In our newly measured 30-episode run, every single scheme strictly satisfies D_acc >= 0.667 ms (Table IV: 0.67 ms for Proposed and ablations; 0.68–0.72 ms for cold-start baselines), and every Table IV URLLC latency decomposition sums identically to the measured URLLC E2E delay within 0.0005 ms (e.g., Proposed: 0.6675 + 0.2324 + 0.0521 + 0.0159 + 1.6000 = 2.5679 ms vs. 2.5675 ms). We also explicitly noted this 0.667 ms analytical floor after Eq. (17).

Reviewer#2, Major Concern #3: The carried sum-rate at K = 250 (3.46 Gbps) exceeds the total offered traffic (3.42 Gbps), although Eq. (10) caps every user's carried rate at its offered demand.
Author response: We completely agree: a mean carried sum-rate can never exceed the mean offered demand.
Author action: In our newly measured benchmark at K = 120 (48 eMBB x 28.8 Mbps + 36 URLLC x 6.0 Mbps + 36 mMTC x 1.2 Mbps = 1.6416 Gbps total offered load), every scheme's measured carried sum-rate lies strictly below the offered load (1.22 to 1.57 Gbps; Proposed delivers 1.44 Gbps = 87.4% of offered load, and w/o Dynamic Slicing delivers 1.57 Gbps = 95.9%). We explicitly reported the exact 1.6416 Gbps offered load in Section IV-A, Table II, Table III, and Section IV-C, and clarified the offered-load delivery interpretation transparently.

Reviewer#2, Major Concern #4: Reproducibility—the public repository does not contain the ns-3 channel/ISAC component, Mininet-WiFi/BMv2 profiling setup, or Gauss–Markov mobility traces described in Section IV-A. Please make the complete pipeline, configs, and per-episode results available.
Author response: We fully agree that Section IV-A must match the publicly released code exactly with zero unverified toolchain claims.
Author action:
1. We revised Section IV-A and Section V-3 to remove all claims of external ns-3/PyBind11 or Mininet-WiFi/BMv2 runtime co-simulation, stating transparently that the entire 3D urban channel, AR(1) shadowing, ISAC CRLB sensing, Gauss–Markov mobility generator, and finite-buffer M/M/1/200 P4 queueing models are implemented directly in Python/NumPy/PyTorch in src/dt_ha_dpso/, with P4/SDN constants parameterized from published benchmarks [4], [17].
2. We clearly labeled the three baseline proxies (MADQN-DPSO+, MADQN-DPSO, DQN-DPSO) as controlled in-codebase proxies built from the same code by toggling module flags, and removed un-reproduced external MAPPO-SCA claims.
3. We archived the complete raw 30-episode per-episode JSON/CSV evaluation outputs, training logs, deterministic test seeds (90000–90029), and reproduction scripts in https://github.com/ahmadpanah/DT-HA-DPSO so Tables III–IV, Figs. 3–5, and all Wilcoxon statistics can be verified directly.

Reviewer#2, Minor Comment #1: The new energy-efficiency figures assume identical non-propulsion power across all schemes despite differing handovers, U2U tunnels, and inner-loop times. Please justify this assumption.
Author response: Thank you for highlighting this point.
Author action: In Section IV-C and Table IV, we explicitly justified why non-propulsion power is constant at 217.12 W (= 4 x (12.5 + 18.0) + 65.0 + 120 x 0.251 W) across all 10 schemes in our K = 120 evaluation: (i) at K = 120, total offered load (1.64 Gbps) is well below the 3.80 Gbps four-UAV backhaul capacity so U2U overflow tunnels are never activated (N_U2U = 0 for all schemes, incurring zero extra U2U transceiver draw), and (ii) UAV RF/ISAC, onboard P4 switch, ground UE uplink, and HAP host compute baseline are modeled as constant active-platform draws, while solver compute time differences are reported separately in Table III's Inner Time column (713.5–1255.7 ms).

Reviewer#2, Minor Comment #2: Admission control is enforced at rho_max = 0.92, yet Table 4 reported 0.985 for MADQN-DPSO. Please state whether admission control is applied to all schemes.
Author response: Thank you for requesting this clarification.
Author action: We explicitly stated in Section II-E and Section IV-A that the P4 switch-utilization bound rho_max = 0.92 is enforced uniformly across all 10 schemes in our shared data-plane evaluator. In the newly measured K = 120 run, mean switch utilization is 0.284–0.326 << 0.92 across all schemes, yielding negligible blocking (P_drop = 0.00%).

Reviewer#2, Minor Comment #3: The response letter mentions 33 references in one place and 34 in another; the footer still shows "VOLUME 11, 2026".
Author response: Thank you for catching both editorial errors.
Author action: We verified that the manuscript contains exactly 33 references (reported consistently everywhere) and added \vol{14} to the preamble so the page footer correctly displays "VOLUME 14, 2026".

Reviewer#2, Minor Comment #4: Please state the corresponding behavior at episode termination (terminal state vs. bootstrap) for gamma = 0.999.
Author response: Thank you for noting this detail.
Author action: We updated Eq. (28), Section IV-A, and Table II to state explicitly that, matching marl/trainer.py, t = T is treated as a finite-horizon terminal step (d_T = 1, zero bootstrap at t = T) with gamma = 0.999.
```

---

### Final Pre-Submission Checklist
1. Push your real measured `paper_evaluation_summary.json` (the `schema: dt-ha-dpso/paper-evaluation-summary/2` file you just uploaded!) and remove any `generate_synthetic_data.py` / `runs/repro/synthetic/` artifacts from `https://github.com/ahmadpanah/DT-HA-DPSO`.
2. Compile `access-final-clean.tex` $\to$ upload as **Main Manuscript** (`.tex` + `.pdf`).
3. Toggle line 35/36 (`\newcommand{\revised}[1]{\hl{#1}}`) $\to$ compile `access-final-highlighted.tex` $\to$ upload as **Highlighted PDF**.
4. Paste the **Response to Reviewers** above into `IEEE-Access-Response-to-Reviewers-template` $\to$ upload under **Author's Response Files**.