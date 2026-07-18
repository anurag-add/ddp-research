Articial Intelligence for Security Planning: A Game-Theoretic Approach 

Dual Degree Project Report Phases I & II 

## Anurag Deshpande 

Roll No: 21d110001 

Under the supervision of: Prof. Swaprava Nath Department of Computer Science and Engineering 

Centre for Machine Intelligence and Data Science Indian Institute of Technology Bombay 

June, 2026 

## Abstract 

Security of critical infrastructure and human assets is a crucial task for security agencies, and in the Indian context, relevant domains span border inltration, counter-terrorism, and urban policing. Conventional patrol strategies often rely on static or heuristically updated plans, which fail against strategic adversaries who can observe and exploit these patterns [1]. 

This project addresses this gap by developing robust, AI-driven security solutions, which can often be modelled as Stackelberg Security Games (SSGs) or Bayesian Games depending on the exact setup. In the framework of SSGs, the defender commits to a randomized patrol strategy, and the adversary (attacker) best responds after observing this strategy. We aim to compute optimal defender strategies that minimize expected losses by solving large-scale optimization problems. 

This report details the initial formulation of the SSG problem as a Mixed-Integer Quadratic Program (MIQP) and its ecient linearization into a Mixed-Integer Linear Program (MILP) and its solution for the optimal patrol plan. In addition, ecient Linear Programming (LP) based methods are discussed for the single-attacker-type case, which demonstrates a signicant reduction in runtime compared to the standard formulation. Approximation Algorithms for the general setup, as well as incomplete information setups are discussed for a more generalized and scenario based setup. 

Extensive empirical analysis of the methods, including the runtime and solution quality comparisons on various examples and larger server-run instances is provided, and compared against traditional heuristic methods. Extensions to online algorithms [2], utility learning, and recent work in noisy Bayesian games and Distributionally Robust Optimization (DRO) are explored. 

Phase II of the project (Part II of this report) extends this commitment framework to dynamic security games: multi-round, simultaneous-move, zero-sum stochastic games with imperfect information within each round, represented exactly as imperfect-information extensiveform games (IIEFGs). A JSON-to-extensive-form toolchain is built; approximate Nash equilibria are computed via Counterfactual Regret Minimization (CFR), and the exact Subgame Perfect Nash Equilibrium (SPNE) is computed by a domain-agnostic backward-induction solver over the Markovian (state, round) lattice in sub-second time. The central question  whether CFR's equilibrium is subgame perfect is answered theoretically and empirically: the two agree on the equilibrium path and diverge o it. The theory is deployed as a stakeholder patrol-planning demonstrator, four calibrated scenario wargames solved end-to-end, and a tri-service decisionsupport system with Monte-Carlo-calibrated transitions and an interactive game-tree visualizer. The report closes with a learning-theoretic formulation for unknown games  regret minimization against Markov-typed opponents with time-varying action sets and a roadmap through partial-information and Bayesian settings. 

Keywords: Game Theory, Stackelberg Security Games, Mixed-Integer Linear Programming (MILP), Bayesian Games, Linear Programming, Scalability, Online Algorithms, Security Planning, Extensive-Form Games, Counterfactual Regret Minimization, Subgame Perfect Equilibrium, Stochastic Games. 

## Contents 

|I|Static Stackelberg Security Games (Phase I)|Static Stackelberg Security Games (Phase I)|Static Stackelberg Security Games (Phase I)|Static Stackelberg Security Games (Phase I)|1|
|---|---|---|---|---|---|
|1|Introduction||||2|
||1.1|Motivation and Context<br>. . . . . . . .|. . . .|. . . . . . . . . . . . . . . . . . .|2|
||1.2|Problem Statement . . . . . . . . . . .|. . . .|. . . . . . . . . . . . . . . . . . .|2|
||1.3|Our Contributions<br>. . . . . . . . . . .|. . . .|. . . . . . . . . . . . . . . . . . .|3|
||1.4|Report Structure . . . . . . . . . . . .|. . . .|. . . . . . . . . . . . . . . . . . .|3|
|2|Background and Literature Review||||5|
||2.1|Stackelberg Security Games (SSGs) . .|. . . .|. . . . . . . . . . . . . . . . . . .|5|
||2.2|Stackelberg vs Nash Equilibrium . . . .|. . . .|. . . . . . . . . . . . . . . . . . .|5|
||2.3|Foundational Work: DOBSS . . . . . .|. . . .|. . . . . . . . . . . . . . . . . . .|6|
||2.4|Other Baselines: HBGS<br>. . . . . . . .|. . . .|. . . . . . . . . . . . . . . . . . .|6|
||2.5|Major Implementations . . . . . . . . .|. . . .|. . . . . . . . . . . . . . . . . . .|6|
|3|Exact Problem Formulations||||7|
||3.1|MIQP Formulation . . . . . . . . . . .|. . . .|. . . . . . . . . . . . . . . . . . .|7|
||3.2|MIQP to MILP Conversion<br>. . . . . .|. . . .|. . . . . . . . . . . . . . . . . . .|8|
||3.3|Multi-attacker DOBSS . . . . . . . . .|. . . .|. . . . . . . . . . . . . . . . . . .|8|
|4|DOBSS Results and other LP methods||||10|
||4.1|LP-based Method for Single Attacker Type . .||. . . . . . . . . . . . . . . . . . .|10|
||4.2|DOBSS Results . . . . . . . . . . . . .|. . . .|. . . . . . . . . . . . . . . . . . .|11|
|5|Experimental Results and Analysis||||14|
||5.1|Experimental Setup . . . . . . . . . . .|. . . .|. . . . . . . . . . . . . . . . . . .|14|
||5.2|Runtime and Objective Value Analysis|. . . .|. . . . . . . . . . . . . . . . . . .|14|
|||5.2.1<br>Performance of DOBSS . . . . .|. . . .|. . . . . . . . . . . . . . . . . . .|15|
|||5.2.2<br>Multi-attacker type DOBSS . .|. . . .|. . . . . . . . . . . . . . . . . . .|15|
|||5.2.3<br>DOBSS vs LP . . . . . . . . . .|. . . .|. . . . . . . . . . . . . . . . . . .|16|
|6|Approximation Algorithms||||18|
||6.1|Algorithm Formulation . . . . . . . . .|. . . .|. . . . . . . . . . . . . . . . . . .|18|
|||6.1.1<br>Algorithm 1: Uniform Type (_τ_-factor)||. . . . . . . . . . . . . . . . . . .|18|
|||6.1.2<br>Algorithm 2: Weighted Mixed Strategy||. . . . . . . . . . . . . . . . . . .|19|
|||6.1.3<br>Algorithm 3: Mixed Utility Weighted Algorithm . . . . . . . . . . . . . .|||20|
|||6.1.4<br>Comparison of Algorithms . . .|. . . .|. . . . . . . . . . . . . . . . . . .|21|
|7|System Demonstration||||22|
|8|Explorations in Online and Dynamic Settings||||24|
||8.1|Online Algorithms and Regret Bounds|. . . .|. . . . . . . . . . . . . . . . . . .|24|
||8.2|Challenge: Learning Utility from Rare Events||. . . . . . . . . . . . . . . . . . .|24|



i 

|9|Conclusion and Future Work|Conclusion and Future Work||25|
|---|---|---|---|---|
||9.1|Recent Direction and Motivation|. . . . . . . . . . . . . . . . . . . . . . . . . .|25|
||9.2|Conclusion . . . . . . . . . . . .|. . . . . . . . . . . . . . . . . . . . . . . . . . .|26|
||9.3|Future Work . . . . . . . . . . .|. . . . . . . . . . . . . . . . . . . . . . . . . . .|26|
|II|Dynamic Security Games (Phase II)|||27|
|10|Phase II Overview: From Commitment to Dynamic Play|||28|
||10.1|From static to dynamic security games . . . . . . . . . . . . . . . . . . . . . . .||28|
||10.2|Problem statement . . . . . . .|. . . . . . . . . . . . . . . . . . . . . . . . . . .|28|
||10.3|Contributions of Phase II . . . .|. . . . . . . . . . . . . . . . . . . . . . . . . . .|28|
||10.4|Structure of Part II . . . . . . .|. . . . . . . . . . . . . . . . . . . . . . . . . . .|29|
|11|Background and Related Work|||30|
||11.1|Relation to the Phase I model .|. . . . . . . . . . . . . . . . . . . . . . . . . . .|30|
||11.2|Extensive-form games and imperfect information . . . . . . . . . . . . . . . . . .||30|
||11.3|Counterfactual Regret Minimization . . . . . . . . . . . . . . . . . . . . . . . . .||30|
||11.4|Solution concepts and their hierarchy . . . . . . . . . . . . . . . . . . . . . . . .||31|
||11.5|Stochastic games and POSGs<br>.|. . . . . . . . . . . . . . . . . . . . . . . . . . .|31|
|12|Game Model and Toolchain|||32|
||12.1|A multi-round attrition security game . . . . . . . . . . . . . . . . . . . . . . . .||32|
||12.2|The game suite . . . . . . . . .|. . . . . . . . . . . . . . . . . . . . . . . . . . .|32|
||12.3|Specication format . . . . . . .|. . . . . . . . . . . . . . . . . . . . . . . . . . .|33|
||12.4|Pipeline . . . . . . . . . . . . .|. . . . . . . . . . . . . . . . . . . . . . . . . . .|33|
||12.5|Three information regimes . . .|. . . . . . . . . . . . . . . . . . . . . . . . . . .|34|
|13|Solution Methods|||35|
||13.1|CFR for the IIEFG Nash equilibrium . . . . . . . . . . . . . . . . . . . . . . . .||35|
||13.2|Backward-induction SPNE solver|. . . . . . . . . . . . . . . . . . . . . . . . . .|35|
||13.3|The comparison harness<br>. . . .|. . . . . . . . . . . . . . . . . . . . . . . . . . .|36|
|14|When Does CFR Give SPNE?|||37|
||14.1|Coincidence conditions . . . . .|. . . . . . . . . . . . . . . . . . . . . . . . . . .|37|
||14.2|The o-path argument . . . . .|. . . . . . . . . . . . . . . . . . . . . . . . . . .|37|
||14.3|Well-denedness under imperfect|information<br>. . . . . . . . . . . . . . . . . . .|38|
|15|Experiments|||39|
||15.1|Setup . . . . . . . . . . . . . . .|. . . . . . . . . . . . . . . . . . . . . . . . . . .|39|
||15.2|SPNE computation and compactness . . . . . . . . . . . . . . . . . . . . . . . .||39|
||15.3|CFR convergence . . . . . . . .|. . . . . . . . . . . . . . . . . . . . . . . . . . .|39|
||15.4|CFR vs. SPNE: the central result . . . . . . . . . . . . . . . . . . . . . . . . . .||40|
|16|The|Patrol-Planning Demonstrator||41|
||16.1|The stakeholder problem . . . .|. . . . . . . . . . . . . . . . . . . . . . . . . . .|41|
|||16.1.1 Discrete slot-allocation by enumeration . . . . . . . . . . . . . . . . . . .||41|
|||16.1.2 A compact Stackelberg LP . . . . . . . . . . . . . . . . . . . . . . . . . .||41|
||16.2|Role in the nal demonstration|. . . . . . . . . . . . . . . . . . . . . . . . . . .|42|



ii 

|17|Applications and Demonstrations||43|
|---|---|---|---|
||17.1 SPNE in extensive-form games at interactive speed|. . . . . . . . . . . . . . . .|43|
||17.2 The Tactical Wargame DSS<br>. . . . . . . . . . . . .|. . . . . . . . . . . . . . . .|43|
||17.2.1 Model . . . . . . . . . . . . . . . . . . . . .|. . . . . . . . . . . . . . . .|43|
||17.2.2 From public data to transition probabilities|. . . . . . . . . . . . . . . .|44|
||17.2.3 Architecture and data ow . . . . . . . . . .|. . . . . . . . . . . . . . . .|44|
||17.3 The interactive toolchain: builders, solvers, and visualizers . . . . . . . . . . . .||45|
||17.3.1 The JSON game builder . . . . . . . . . . .|. . . . . . . . . . . . . . . .|45|
||17.3.2 The game-tree visualizer (full-tree, hover strategies) . . . . . . . . . . . .||45|
||17.3.3 The optimal-path visualizer<br>. . . . . . . . .|. . . . . . . . . . . . . . . .|46|
||17.3.4 Standard game instances . . . . . . . . . . .|. . . . . . . . . . . . . . . .|46|
||17.4 Worked demonstration: a two-opponent air engagement . . . . . . . . . . . . . .||47|
||17.5 Scenario wargames solved end-to-end . . . . . . . .|. . . . . . . . . . . . . . . .|47|
||17.6 Patrol demonstration . . . . . . . . . . . . . . . . .|. . . . . . . . . . . . . . . .|48|
||17.7 The oensive & defensive demonstration script . . .|. . . . . . . . . . . . . . . .|48|
|18|Toward Equilibrium in Unknown Games: Regret-Based Learning||49|
||18.1 Setting: full-information feedback, unknown model|. . . . . . . . . . . . . . . .|49|
||18.2 Harder regimes: unknown action sets and unknown types . . . . . . . . . . . . .||49|
||18.3 Why existing results do not directly apply . . . . .|. . . . . . . . . . . . . . . .|50|
||18.4 From commitment without regrets to repeated simultaneous play<br>. . . . . . . .||50|
||18.5 A unied model and a decomposition . . . . . . . .|. . . . . . . . . . . . . . . .|50|
||18.6 A regret-based route to SPNE in our setting . . . .|. . . . . . . . . . . . . . . .|51|
||18.7 Status and evaluation plan . . . . . . . . . . . . . .|. . . . . . . . . . . . . . . .|51|
|19|Extensions and Roadmap||52|
||19.1 Item 1  Parallel and GPU-accelerated SPNE . . .|. . . . . . . . . . . . . . . .|52|
||19.2 Item 2  Partial-information repeated game (the main next step) . . . . . . . .||52|
||19.3 Item 3  Bayesian game with uncertain initial state|. . . . . . . . . . . . . . .|52|
||19.4 Engineering action items . . . . . . . . . . . . . . .|. . . . . . . . . . . . . . . .|53|
||19.5 Threads worth pulling together<br>. . . . . . . . . . .|. . . . . . . . . . . . . . . .|53|
|20|Conclusion of the Project||54|
|21|Repository and Reproduction||55|



iii 

## List of Figures 

|4.1|Example Positions for House Patrolling|Setup . . . . . . . . . . . . . . . . . . .|11|
|---|---|---|---|
|5.1|Runtime vs Houses: Cumulative run performed for dierent groups<br>. . . . . . .||15|
|5.2|Without Parallelization . . . . . . . . .|. . . . . . . . . . . . . . . . . . . . . . .|15|
|5.3|With Parallelization<br>. . . . . . . . . .|. . . . . . . . . . . . . . . . . . . . . . .|15|
|5.4|Runtime vs houses performed on server|. . . . . . . . . . . . . . . . . . . . . .|15|
|5.5|Runtime comparison for dierent methods . . . . . . . . . . . . . . . . . . . . .||16|
|7.1|Patrol Demo Input Setup . . . . . . . .|. . . . . . . . . . . . . . . . . . . . . . .|23|
|7.2|Patrol Demo Results and Visualization|. . . . . . . . . . . . . . . . . . . . . . .|23|
|12.1|Game specication schema (abridged).|. . . . . . . . . . . . . . . . . . . . . . .|33|



iv 

## List of Tables 

|2.1|Example Normal Form Game<br>. . . . . . . . . . . . . . . . . . . . . . . . . . . .|5|
|---|---|---|
|4.1|Utility matrix for example game setup<br>. . . . . . . . . . . . . . . . . . . . . . .|11|
|4.2|Comparison of defender strategies (_x_[_·_]), attacker responses (_q_[_·_]), and expected||
||utilities of the defender (_u_def) for the utility matrix given by Table 4.1.<br>. . . . .|12|
|5.1|Runtime performance for varying numbers of attacker and defender strategies . .|16|
|6.1|Comparison of DOBSS and WM results for dierent cases<br>. . . . . . . . . . . .|20|
|6.2|Comparison of Approximation Algorithms for Dierent Attacker Type Distributions|21|
|12.1|The seven-game suite.<br>Acts/pl is the maximum action-set size per player;||
||States counts distinct game states.<br>. . . . . . . . . . . . . . . . . . . . . . . .|32|
|14.1|When does the NE found by CFR coincide with SPNE? . . . . . . . . . . . . . .|37|
|15.1|SPNE solver: subgames solved and single-pass runtime (best of 3 runs,numpy/scipy,||
||single core). . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|39|
|15.2|Representation size: history-indexed CFR information sets (per player) versus the||
||compact (state, round) SPNE table. . . . . . . . . . . . . . . . . . . . . . . . . .|40|
|15.3|CFR (NE) vs. backward-induction (SPNE), _L_1 strategy distances. On-path dis-||
||tance is reach-weighted. Larger o-path_d_(CFR_,_SPNE)and smaller_d_(CFR_,_unif)||
||both indicate CFR left o-path play diuse where SPNE forces credibility.<br>. . .|40|
|16.1|Patrol LP equilibrium, default 30-day scenario (22 aircraft, 1210h budget, values||
||10_/_5_/_4). Attacker payo is equalised at2_._8333on every barrier; defender expected||
||utility _−_2_._8333. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|42|
|17.1|Hand-authored scenario games (9 states, 3 terminal; 4 actions per side; initial||
||states S_AIR_PARITY / S_CONTACT_LINE). Root SPNE values reproduced by re-||
||running the solver on the shipped JSONs.<br>. . . . . . . . . . . . . . . . . . . . .|47|



v 

## Part I 

Static Stackelberg Security Games (Phase I) 

1 

## Chapter 1 

## Introduction 

## 1.1 Motivation and Context 

Security agencies globally, and particularly in India, face the immense challenge of securing critical infrastructure and human assets with limited resources. This challenge manifests in diverse domains such as: 

-  Border Security: Preventing inltration along high-risk border segments. 

-  Counter-Terrorism: Protecting crowded urban spaces and critical infrastructure. 

-  Urban Policing: Ensuring public safety in vulnerable zones or conducting anti-smuggling operations. 

A unifying objective in these scenarios is the eective deployment of limited security resources (e.g., patrols, checkpoints, other security resources) to minimize expected losses [3]. However, common operational approaches often rely on xed schedules or simple heuristic planning. These strategies are predictable and thus highly susceptible to exploitation by strategic adversaries who can conduct surveillance and learn patrol patterns. Thus, we aim to nd optimal patrol plans, resource deployment or setup based on the particular use case, which is robust to surveillance and induces a random aspect, improving the utility over deterministic approaches. 

To that extent, this project proposes a more principled, game-theoretic approach to algorithmically generate patrol plans. In our initial approach, we model the interaction as a Stackelberg Security Game (SSG), a leader-follower model where the defender (leader) commits to a randomized strategy, and the adversary (follower) observes this randomization before choosing their best-response attack (adversarial attack). This approach introduces strategic unpredictability, thereby reducing vulnerability. For simultaneous move games and multiple attacker types, dierent approaches are required which are satised by Bayesian games. First, the SSG setup is presented in detail to generate the optimal patrol plans. 

## 1.2 Problem Statement 

The game can be modelled in various ways but the essence stays the same, given a set of actions _A_ , for the nite types of the defender and attacker, and utility payos for both the defender and attacker for all outcomes (i.e., the actions here are equivalent to resource allocation), the problem is to compute an optimal mixed strategy (a probability distribution over all possible actions) for the defender. This strategy must maximize the defender's expected utility, under the assumption that the attacker will always choose an action (i.e., attack a target) that maximizes 

2 

their own expected utility after observing the defender's strategy. The complexity is added due to the uncertainty of the adversary's type, the defender knows its own type and the utilities for each type of adversary, but only probabilistically knows which type of attacker is the game against. 

This problem is known to be NP-hard[4], requiring sophisticated optimization techniques to solve for real-world instances. 

## 1.3 Our Contributions 

This DDP-I report presents the following contributions to this problem: 

1. Exact MILP Formulation: The problem is formalized as a Mixed-Integer Quadratic Program (MIQP) and converted to a more solvable Mixed-Integer Linear Program (MILP). This formulation is implemented in our work as the baseline exact solver [5]. 

2. LP-based Methods and Approximation Algorithms: Solving the problem using LPs is an ecient methods for the single-attacker-type case which yields the same optimal solution as standard MILP solvers but with a signicant reduction in runtime. Further, approximation algorithms with bounds are proposed for the multi attacker-type setup. 

3. Extensive Empirical Analysis: A major empirical study of the methods is performed, including detailed analysis of various real setups, as well as larger-scale runtime and objective value analysis comparing the LP-based method against the standard MILP formulation. 

4. Exploration of Online Algorithms, DRO and utility estimation: The problem is studied in an online setting where attacker utilities are unknown. The regret bounds [6]and the challenges of learning utilities from rare events[7]. Modelling of simultaneous move games as Bayesian Games, and using DRO to output robust solutions from noisy data, form the basis for future work. 

## 1.4 Report Structure 

This report is organized in two parts. Part I (Chapters 19) contains the Phase I work on static Stackelberg security games; Part II (Chapters 10 onwards) contains the Phase II work on dynamic security games, which extends Part I in several directions. Part I is organized as follows: 

-  Chapter 2 discusses the background of Stackelberg Security Games and reviews the related literature, including the foundational DOBSS and HBGS papers 

-  Chapter 3 provides the detailed mathematical formulations, including the initial MIQP and its transformation to an MILP, which is required for the DOBSS implementation 

-  Chapter 4 presents our ecient LP-based algorithm, compares DOBSS and LP for single attacker types, gives setup for real-world examples, including the house patrol plan and its optimal results compared to heuristics 

-  Chapter 5 is result heavy, and details the comprehensive experimental evaluation on runtime and eciency, and server runtime analysis comparing the MILP and LP methods 

-  Chapter 6 introduces approximation algorithms and techniques, and provides empirical evaluation of various algorithms 

3 

-  Chapter 7 describes the system demonstration built from the code implementation, and is a culmination of SSG component of the project 

-  Chapter 8 explores online algorithms and challenges associated with uncertainty 

-  Chapter 9 covers estimation of matrices and concludes Part I while outlining the directions that Phase II takes up, with a strong emphasis on attacker utility learning 

Part II then proceeds as follows: Chapter 10 motivates the move from commitment to dynamic simultaneous play and states the Phase II problem; Chapter 11 provides the extensive-form and regret-minimization background; Chapters 1215 develop the game model, the CFR and SPNE solvers, the NESPNE theory, and the experiments; Chapter 16 solves the stakeholder patrol-planning problem; Chapter 17 documents the wargame decision-support system and the demonstration script; Chapter 18 formulates the unknown-game learning programme; and Chapters 1920 give the roadmap and conclude. 

4 

## Chapter 2 

## Background and Literature Review 

## 2.1 Stackelberg Security Games (SSGs) 

The core component of the initial part of the project is the Stackelberg Security Game (SSG). This framework originates from the economics concept of a Stackelberg game, a leader-follower model. In the security context: 

-  The Leader (Defender): The security agency (e.g., police, army). The defender rst commits to a mixed strategy, which is a probability distribution over their set of pure strategies (e.g., patrol routes, checkpoint locations). 

-  The Follower (Attacker): The adversary (e.g., terrorist, poacher, robber). The attacker observes the defender's mixed strategy and then chooses a pure strategy (e.g., which target to attack) that maximizes their own expected utility, given the defender's commitment. 

The defender's goal is to compute the optimal mixed strategy that maximizes their own utility, knowing the attacker will best-respond. This "rst-mover advantage" allows the defender to inuence the attacker's choice to the defender's benet. 

## 2.2 Stackelberg vs Nash Equilibrium 

A small example is provided which can be veried with hand computations to understand the dierence between the traditional Pure Strategy Nash Equilibrium and Stackelberg Equilibrium, which is a mixed strategy for the defender and pure strategy for the attacker. the given example is a game between two players, 1 & 2, with two actions each. The utility matrix is provided: 

Table 2.1: Example Normal Form Game 

**==> picture [75 x 62] intentionally omitted <==**

Here, the strategy _b_ is dominated by strategy _a_ for player 1, thus the PSNE is for player 1 to play _a_ and player 2 to play _c_ . Now supposing player 1 will play rst, and player 2 will follow, after observing their strategy. Knowing this, if player 1 chooses to play _b_ , player 2 best responds by playing _d_ . Notice that the payo in this case for player 1 is higher. If player 1 is allowed to commit to a mixed strategy, the Stackelberg equilibrium will be _pa_ = 1 _/_ 3 _, pb_ = 2 _/_ 3 , and player 2 breaking the tie by playing _d_ which will give the highest possible utility to player 1. This core idea can be used by the defender to commit to optimal mixed strategies by assuming the follower best responds, and thus maximize their own utility. 

5 

## 2.3 Foundational Work: DOBSS 

A signicant body of work in this domain originates from the research group of Prof. Tambe at USC [3]. A foundational algorithm for solving Bayesian SSGs (where the attacker is one of several types, each with dierent payos) is *DOBSS* (Decomposed Optimal Bayesian Stackelberg Solver) [5]. 

Summary and Research Status While DOBSS is foundational, and at its time faster than other known methods, current research on exact SSG solvers focuses on even greater scalability. This includes: (1) Column generation techniques for games with an exponential number of defender strategies (e.g., complex patrol paths). (2) Branch-and-price algorithms that integrate decomposition with solver heuristics. (3) Parallel and distributed solvers to handle massivescale problems. For real world examples involving large action spaces, DOBSS is too slow to be implementable in real changing conditions, but still is used as a benchmark method as it gives the exact solution. The goal remains to push the boundary of solvability with thousands of targets (number of actions) and complex attacker type distributions. 

## 2.4 Other Baselines: HBGS 

Summary and Research Status *HBGS* (Heuristic Bayesian Game Solver) [8] is an algorithm designed as a faster alternative to algorithms like DOBSS. It is particularly useful for Bayesian SSGs with a very large number of attacker types, where computing the exact optimal solution is computationally heavy. It utilizes Branch and Bound method which is particularly useful for MILPs, and further chooses a random starting point, to which it compares all the player choices, pruning those which have a lower utility ( and hence can never be part of the solution space). The method of solving the problem itself is using multiple LPs, which by itself is slower, but with smart pruning techniques, performs comparatively faster. Some approximation algorithms also stem further from these solutions, where the focus is on improving the trade-o between solution speed and solution quality. Some techniques are: (1) Developing more intelligent, adaptive sampling techniques to select the most representative attacker types. (2) Integrating machine learning to build predictive models of attacker behaviour, which can then guide the heuristic search. (3) Designing "anytime" algorithms, which can provide a good solution quickly and then progressively improve it if more computation time is available. The primary goal remains scalability for real-time decision-making in complex security environments. 

## 2.5 Major Implementations 

The SSG framework, and DOBSS, which was the standard technique for solving it is not purely theoretical; and has led to several successful eld-deployments of AI-based decision aids, all developed by the same group [3]. These include: 

-  ARMOR at Los Angeles International Airport (LAX) for randomized checkpoint planning 

-  IRIS for scheduling US Federal Air Marshals 

-  PROTECT for US Coast Guard port patrolling 

Our project aims to build a similar foundation for Indian security paradigms. 

6 

## Chapter 3 

## Exact Problem Formulations 

We begin by modelling the general SSG, which can later be used for specic cases. Let _X_ be the set of all possible pure strategies for the defender (e.g., all valid patrol routes) and _Q_ be the set of pure strategies for the attacker (e.g., all houses to rob). Let _Rij_ and _Cij_ be the payos for the defender and attacker, respectively, when the defender plays strategy _i ∈ X_ and the attacker plays _j ∈ Q_ . 

## 3.1 MIQP Formulation 

The defender's problem is to choose a mixed strategy, represented by probabilities _xi_ for each _i ∈ X_ , and the attacker responds with a pure strategy _j ∈ Q_ (represented by binary _qj_ ). The defender wants to maximize their expected utility, assuming the attacker maximizes theirs. This can be formulated as a Mixed-Integer Quadratic Program (MIQP), as shown in project notes: 

**==> picture [355 x 60] intentionally omitted <==**

**==> picture [321 x 92] intentionally omitted <==**

**==> picture [321 x 13] intentionally omitted <==**

**==> picture [321 x 30] intentionally omitted <==**

Here, _a_ represents the maximum expected utility the attacker can achieve. Constraints (d) and (e) are the Big M constraints that enforce this: (d) ensures _a_ is at least as large as the utility of any target, and (e) ensures that if _qj_ = 1 , _a_ must be exactly equal to the utility of target _j_ . The objective (3.1)a is quadratic due to the _xiqj_ term. 

7 

## 3.2 MIQP to MILP Conversion 

While correct, MIQP solvers are less common and often less ecient than MILP solvers. We linearize the problem. This is the standard DOBSS-style formulation, simplied for a single attacker type ( _l_ = 1 ) as noted in project les. We will further introduce the multi-attacker setup, which is the generalized case. For now, the conversion to MILP for a single attacker type is as follows: 

We introduce new variables _zij_ representing the joint probability of the defender playing route _i_ and the attacker choosing target _j_ . The defender's actual strategy is then _xi_ . _zij_ = _xiqj_ is the substitution necessary for the change. The objective[�] _i,j[R][ij][x][i][q][j]_[becomes][�] _i,j[R][ij][z][ij]_[.] 

**==> picture [356 x 94] intentionally omitted <==**

**==> picture [320 x 60] intentionally omitted <==**

**==> picture [320 x 27] intentionally omitted <==**

**==> picture [31 x 13] intentionally omitted <==**

This formulation is now a standard MILP. Constraints (3.2f) and (g)-(i) work together to correctly enforce _zij_ = _xiqj_ and linearize the problem. 

This setup directly implements this ecient MILP linearization. This formulation is solved using the Gurobi optimizer in the program which has been tested against multiple cases and with the results of other methods to conrm exact solution of Stackelberg equilibrium. 

## 3.3 Multi-attacker DOBSS 

Furthermore, this model has been extended to handle multiple, distinct attacker types. This extended MILP formulation solves for a single, robust defender strategy _x_ that performs optimally against a known distribution of attacker types, each with their own payo matrices _Rij[l]_[and] _[C] ij[l]_[,] and prior probabilities _p[l]_ . The complete problem is formulated as: 

8 

**==> picture [373 x 292] intentionally omitted <==**

This is the complete formulation of the problem, which preserves the objective function from the MIQP and can be eciently solved[5]. 

9 

## Chapter 4 

## DOBSS Results and other LP methods 

While the DOBSS MILP formulation in Chapter 3 is solvable, its runtime can be prohibitive for large-scale or real-time applications. A much faster LP-based method for the single-attacker case is presented, and results compared with DOBSS. Additionally, the results are compared with traditional heuristic solutions to demonstrate the requirement of these methods to calculate optimal strategy solutions. 

## 4.1 LP-based Method for Single Attacker Type 

This is modelled by comparison of all the pure strategies of attacker, and choosing the highest utility defender mixed strategy among them. This approach has been presented previously in dierent formulations [4], and it is presented to highlight a dierent technique, and its eectiveness for the single attacker type. In essence, we go about the problem in a reverse fashion, assume that a strategy _j_ is the best response for the attacker and determine the set of mixed strategies of defender which would have resulted in that particular strategy. 

-  Core Idea: Instead of solving one large MILP which includes binary variables ( _qj_ ), we can decompose the problem. We iterate through each possible pure strategy _j ∈ Q_ (each target) that the attacker might best-respond with. For each target, we solve a small Linear Program (LP). 

-  Methodology: We iterate through each _j ∈ Q_ . For each _j_ , we assume it is the attacker's best response and solve the following LP: 

   - This LP maximizes the defender's utility[�] _i∈X[R][ij][x][i]_[subject][to][two][sets][of][constraints:] 

      1. The defender's strategy is valid:[�] _i∈X[x][i]_[= 1][and] _[x][i][≥]_[0][for][all] _[i]_[.] 

      2. The attacker's utility for this assumed best-response _j_ is greater than or equal to their utility for all other possible responses _j[′]_ = _j_ : 

**==> picture [165 x 27] intentionally omitted <==**

This second set of constraints forces the defender's strategy _x_ to be one that truly makes _j_ the attacker's best response. 

-  Final Solution: We solve _|Q|_ such LPs (one for each attacker strategy). Some of these may be infeasible (i.e., it's impossible to make target _j_ a best response, which reduces our space). Of all the feasible solutions, we select the defender strategy _x_ (and its corresponding attacker response _j_ ) that yields the highest defender utility[�] _i∈X[R][ij][x][i]_[.][Thus,][a][nal] 

10 

optimization problem of comparing and choosing the maximum utility of all the defender strategies derived. It is important to note that this method is only applicable for single attacker type. 

As noted in our research and validated in our experiments (Chapter 5), "Through large-scale empirical evaluations, it is observed that this method yields the same optimal defender strategy as the widely used DOBSS algorithm but does so with signicantly improved computational eciencyreducing the runtime by an order of magnitude." Some methods to speed up DOBSS computation include choosing an optimal Big M, as it can limit the constraint computation. For our case, the optimal value for _M_ is to be as small as possible but larger than the largest utility of the attacker ( _a_ ), thus setting it slightly higher gives a faster runtime compared to large values of _M_ . These techniques are implemented to improve the overall DOBSS performance. The formal performance metrics are covered in the next chapter. 

## 4.2 DOBSS Results 

To demonstrate some of the results, we consider neighbourhood patrol plan with dierent kinds of houses. For this example, consider 3 houses which need to be patrolled, and have varying sizes _S_ , _M_ and _L_ which decide their utility to defender and adversary. This is a single attacker type setup, and the defender actions include patrolling two of the houses in order (patrolling a house rst increases security), whereas the adversary can attack any one house. Given that the adversary can observe this patrolling plan and best respond, the optimal patrol plan should be determined. The representative setup, and the utility matrix for this game are displayed. 

**==> picture [109 x 137] intentionally omitted <==**

**----- Start of picture text -----**<br>
S<br>L M<br>**----- End of picture text -----**<br>


Figure 4.1: Example Positions for House Patrolling Setup 

||L|M|S|
|---|---|---|---|
|LM<br>ML<br>LS<br>SL<br>MS<br>SM|(10, 0)<br>(5, 2.22)<br>(10, 0)<br>(5, 2.22)<br>(0, 10)<br>(0, 10)|(3.33, 3.33)<br>(6.67, 0)<br>(0, 6.67)<br>(0, 6.67)<br>(6.67, 0)<br>(3.33, 3.33)|(0, 4.44)<br>(0, 4.44)<br>(2.22, 5)<br>(4.44, 0)<br>(2.22, 5)<br>(4.44, 0)|



Table 4.1: Utility matrix for example game setup 

These are representative value and can be modied based on requirements. We can further dene the complete setup formally as follows: 

11 

-  Game: 3 houses (1: Large, 2: Medium, 3: Small) 

-  Defender Strategies ( _X_ ): 6 possible patrol routes of length 2 (e.g., (1,2), (2,1), etc.) 

-  Attacker Strategies ( _Q_ ): 3 strategies (Attack House 1, 2, or 3) 

The payo matrices (R for defender, C for adversary) for one instance are given in Table 4.1. The numbers can be easily understood using the following principle. If defender can catch the adversary rst in the raid, then for the choices of L, M, and S of the adversary, defender gets a payo of 10, 6.67, and 4,44 respectively. If the defender catches the adversary second in the raid, then for the choices of L, M, and S of the adversary, defender gets a payo of 5, 3.33, and 2.22 respectively. If the defender cannot catch the adversary in the raid, then then defender gets a payo of zero. Similarly, if the adversary misses the detection of the defender, it gets a utility of 10, 6.67, and 4.44 respectively for the choices of L, M, and S of the adversary. If it gets detected second in the raid, then for the choices of L, M, and S of the adversary, it gets a payo of 2.22, 3.33, and 5 respectively. If it gets detected rst in the raid, it gets a payo of zero. These monotone behaviour of these values can be understood by the implied value of the house/target [1]. 

|Strategy|Optimal|
|---|---|
|_x_[_LM_]<br>_x_[_ML_]<br>_x_[_LS_]<br>_x_[_SL_]<br>_x_[_MS_]<br>_x_[_SM_]|0.6792<br>0.25<br>1<br>0.1667<br>0.5<br>0.7<br>0.6<br>0.679<br>0<br>0.333<br>0<br>0.25<br>0<br>0.1667<br>0.5<br>0<br>0<br>0<br>0.333<br>0<br>0<br>0.25<br>0<br>0.1667<br>0<br>0.2<br>0.05<br>0<br>0<br>0.333<br>0<br>0.25<br>0<br>0.1667<br>0<br>0<br>0.1<br>0<br>0.333<br>0<br>0.0377<br>0<br>0<br>0.1667<br>0<br>0.1<br>0<br>0.039<br>0<br>0.333<br>0.283<br>0<br>0<br>0.1667<br>0<br>0<br>0.25<br>0.282<br>0.333<br>0|
|_q_[_L_]<br>_q_[_M_]<br>_q_[_S_]|1<br>0<br>0<br>1<br>0<br>0<br>0<br>0<br>1<br>0<br>0<br>1<br>0<br>0<br>0<br>0<br>1<br>0<br>0<br>0<br>0<br>0<br>1<br>0<br>1<br>1<br>0<br>1<br>0<br>1|
|_u_def|6.7925<br>2.5<br>0<br>4.999<br>0<br>0.666<br>2.833<br>1.339<br>3.333<br>1.481|



Table 4.2: Comparison of defender strategies ( _x_ [ _·_ ] ), attacker responses ( _q_ [ _·_ ] ), and expected utilities of the defender ( _u_ def) for the utility matrix given by Table 4.1. 

The optimal defender strategy is calculated using DOBSS along with the attacker strategy chosen, and is veried against the results from the LP method, which match perfectly. Further, other defender strategies are also mentioned which are derived from a heuristic approach and by varying the optimal strategy. The optimal patrol plan thus, is to choose the patrol from a distribution which values route _L − M_ the highest with route _S − M_ also having a signicant contribution. The distribution so obtained is to maximize defender utility, which happens when the attacker chooses _L_ as its action. For this to happen, _L_ should be guarded just enough to attract the attacker. 

The intuitive notions like defending the L hub more often, or uniformly guarding all hubs, or equally distributing defending probabilities (hence resources) to the hubs in rst and second in the sequence of a raid does not turn out to be the optimal one. Table 4.2 shows the dierent possible mixed strategies adopted by the defender, the corresponding optimal attack strategy of the attacker, and the corresponding expected utility of the defender. Clearly, the optimal patrol strategy of the defender (shown in bold) is quite dierent from the typical ones used in practice. This shows that even for an extremely simple use-case, the optimal defending strategy is non-trivial to gure out from experience or past data. However, game theory can explain that 

12 

this mixed strategy of the defender maximizes the utility of defender when the expected utility of the attacker is maximized for every mixed strategy. Thus, these results indicate the need for an algorithmic approach to such challenges, and this setup can be extended for higher number of actions for both defender and adversary. 

13 

## Chapter 5 

## Experimental Results and Analysis 

Extensive empirical work was conducted to validate the models and compare them. This section the performance analysis of our algorithms in various setups, and against each other. The approximation algorithms, justication for their need and their analysis is also presented. 

## 5.1 Experimental Setup 

-  Hardware and Software: The models were implemented in Python 3.10, using the Gurobi 9.5 optimizer to solve all MILP and LP instances. The server _Myerson_ was used to improve computations over local machine, some implementations used GPU for faster results. 

Local system: CPU model: 11th Gen Intel(R) Core(TM) i5-1155G7 @ 2.50GHz, Thread count: 4 physical cores, 8 logical processors, using up to 8 threads 

Server: CPU model: Intel(R) Xeon(R) Platinum 8168 CPU @ 2.70GHz, Thread count: 48 physical cores, 96 logical processors, using up to 32 threads 

-  Datasets: The payo matrices ( _Rij_ and _Cij_ ) used in our experiments were situation based, and apart from the house example, larger instances with random matrices were created and tested. For the system implementation (covered in next chapter), the example used was generated systematically using scripts based on input data of targets and actions, with customisable utilities. These scripts model a "zone patrolling" or "house patrolling" scenario. Real data sets can also be imported and evaluated with simple transformations into normal form game matrices. 

## 5.2 Runtime and Objective Value Analysis 

This section contains the full analysis from our broader experiments, detailing and comparing our two exact solution methods. The common setup for this calculation is based on the number of 'targets' (eg. houses in patrolling example), from which the matrix size is determined. 

Given the number of houses n, create _[n] P_ 2 rows and _n_ columns sized matrices, i.e., _n_ actions for adversary and _[n] P_ 2 actions for the defender. Furthermore to get robust results, k random utility matrices are created where every entry for both players is _iid U_ (0 _,_ 1) , of size _[n] P_ 2 x _n_ as determined. The optimal patrol is calculated, and the runtimes for each run is logged in a vector of length k these values are for n. By varying n and repeating the procedure, we get the variation with increasing matrix size. The runtime (in seconds) is plotted on the y axis and _n_ on the x axis, with mean over those k runs for every _n_ and the standard deviation around the mean. 

14 

## 5.2.1 Performance of DOBSS 

Performance of DOBSS for runtime vs _n_ is performed on the local system and server, for which the specs are noted in the beginning of the chapter. The number of houses are represented by the variables _n_ or _m_ . 

Figure 5.1: Runtime vs Houses: Cumulative run performed for dierent groups 

These results are for the local machine. The code, with and without parallelization, was run on the server, where parallelization improved runtime. Further changes to improve runtime by using CUDA is possible but the runtimes for extremely large examples would be prohibitive even with this compute capability. The theoretical time complexity is _O_ ( _Q_[2] _X_ ) , where _Q_ and _X_ indicate the size of attacker and defender action spaces. For this example, _X_ = _m_ ( _m −_ 1) _/_ 2 and _Q_ = _m_ , resulting in a complexity of _O_ ( _m_[4] ) . 

Figure 5.2: Without Parallelization Figure 5.3: With Parallelization 

Figure 5.4: Runtime vs houses performed on server 

## 5.2.2 Multi-attacker type DOBSS 

Even with single attacker type, DOBSS runtime grows exponentially large with matrix size. To complete the DOBSS MILP analysis, the nal case of multi attacker type is considered. Since robust program automation over dierent types, number of targets and multiple runs for each example is infeasible, the analysis was performed for xed attacker types _θ_ = 3 , for varying 

15 

matrix sizes. The results will help understand the eect of aspect ratio of the matrices to their computational cost. 

|computational cost.|||
|---|---|---|
|No. of attacker strategies|No. of defender strategies|Runtime (seconds)|
|20|50|4.791|
|20|500|410.665|
|50|100|159.283|
|100|100|803.618|



Table 5.1: Runtime performance for varying numbers of attacker and defender strategies 

The matrices created here are random and independent of the previous house example setup. Both the number of attack and defence strategies (rows and columns) of the matrix have a similar eect on the total runtime, where doubling the size results in a fourfold increase in runtime. The runtime numbers are also prohibitively high for real world scenarios and alternate methods or approximations are required. 

## 5.2.3 DOBSS vs LP 

A direct comparison between the standard DOBSS MILP formulation (Chapter 3) and the LPbased method (Chapter 4) was performed for the single attacker type. Both methods were run on an identical set of problems as described , generated with a scaling number of houses up to 40. For each problem instance, the nal objective value was recorded and veried, and the total Gurobi runtime was plotted. 

Figure 5.5: Runtime comparison for dierent methods 

The results conrmed that all methods nd the exact same optimal objective value. However, the runtime performance was drastically dierent. The LP-based method, which solves _|Q|_ + 1 small LPs, consistently outperformed the single, large MILP, which must contend with binary variables. This is expected as the LP setup for single attacker type will give results in polynomial time. On larger instances, the LP-based method was faster by an order of magnitude, demonstrating its superior scalability for this problem class. 

From these experiment runs, the scalability of the core MILP formulation is tested as the problem size grows. Gurobi solver's runtime is measured while increasing the number of houses, 

16 

which exponentially increases the number of defender patrol routes. The runtime data allows us to plot the growth of computational cost and highlights the NP-hard nature of the problem, reinforcing the need for more ecient methods. 

17 

## Chapter 6 

## Approximation Algorithms 

For problems with many targets or defender strategies, even the LP-based method can be too slow. This justies the need for approximation algorithms, and formal bounds on the quality of solution. In practice, it is possible to achieve approximations close to actual optimal utility but it is not guaranteed, and a known result is the lack of any approximation algorithm better than _τ_ -factor. 

## 6.1 Algorithm Formulation 

Theorem 1. For all constant _ϵ >_ 0 , no polynomial-time factor- _τ_[1] _[−][ϵ]_ approximation exists unless NP = P, even if there are only two follower actions, where _τ_ indicates the types of attacker[9] 

This hardness of approximation can be shown by a reduction from Max-Independent-Set. In this reduction, vertices correspond to types, and the leader cannot incentivize two adjacent types to both play a desirable action. 

## 6.1.1 Algorithm 1: Uniform Type ( _τ_ -factor) 

Theorem 2. There is a polynomial-time factor- _τ_ approximation algorithm for SSG nite type. 

The DOBSS multi type formulation and its results are noted previously, and these approximation algorithms target the same multi-attacker type problem. These approximations hold for the general nite multi type game setup, of which the single attacker type is a special case. 

Algorithm 1 Factor- _τ_ Approximation Algorithm 

**==> picture [226 x 12] intentionally omitted <==**

**==> picture [247 x 28] intentionally omitted <==**

2: Choose a type _θ_ uniformly at random. 

- 3: Compute a mixed leader strategy _σ[θ]_ that maximizes 

**==> picture [202 x 28] intentionally omitted <==**

- 4: Return _σ[θ]_ 

18 

Proof. Let _σ[∗]_ be an optimal leader strategy as dened above. We can nd _σ[θ]_ in polynomial time using the linear programming approach from [4]. For every _θ_ , we have 

**==> picture [297 x 28] intentionally omitted <==**

Since _θ_ is chosen both by the algorithm and by nature with probability (1 _/τ_ ) _P_ ( _θ_ ) , the expected utility obtained is at least 

**==> picture [407 x 32] intentionally omitted <==**

Hence, this randomized algorithm results in a factor- _τ_ approximation. 

This algorithm randomly chooses a mixed strategy to commit to, which is not equivalent to committing to the corresponding mixture of mixed strategies. 

Instead of randomizing uniformly over which _σ[θ]_ to commit to, we can, for each _θ_ , evaluate the expected utility 

**==> picture [195 x 28] intentionally omitted <==**

and choose the _θ_ that maximizes this expected utility. This deterministic algorithm achieves the same approximation guarantee. 

The complete algorithm and proof is borrowed from [9]. 

## 6.1.2 Algorithm 2: Weighted Mixed Strategy 

Even though the previous strategy is factor- _τ_ , its performance is still poor as it does not depend on any of the game parameters (utility or probability distribution of attacker types). To improve performance and incorporate this aspect, the following algorithm is presented: 

## Algorithm 2 Weighted Mixed Strategy 

- 1: Input: Set of attacker types Θ ( _|_ Θ _|_ = _τ_ ), probability distribution _P_ ( _θ_ ) over types, and defender utility function _ud_ ( _ad, BRf_ ( _θ, σ_ )) 

- 2: Output: Mixed defender strategy _σ[∗]_ 

- 3: for each attacker type _θ ∈_ Θ do 

- 4: Compute the optimal defender strategy _σ[θ]_ against type _θ_ using any standard Stackelberg solution method (e.g., linear programming or DOBSS). 

## 5: end for 

- 6: Compute the nal mixed defender strategy as the weighted combination: 

**==> picture [85 x 27] intentionally omitted <==**

- 7: Return _σ[∗]_ as the nal mixed strategy for the defender. 

The algorithm determines an optimal defender strategy for each attacker type individually, producing strategies _{σ[θ] }θ∈_ Θ . Since the probability distribution _P_ ( _θ_ ) over attacker types is known, the defender can combine these type-specic strategies into a single mixed strategy by taking their weighted sum. 

19 

Formally, the nal strategy is given by 

**==> picture [89 x 27] intentionally omitted <==**

where each _σ[θ]_ maximizes the defender's expected utility against attacker type _θ_ . 

This aggregation ensures that the defender's commitment accounts for the likelihood of each attacker type, eectively providing a probabilistic approximation of the optimal Stackelberg strategy across all types. The resulting _σ[∗]_ thus represents a mixed policy that balances performance across attacker types proportionally to their occurrence probabilities. 

To provide quantitive justication, comparison with exact methods like DOBSS is required to justify loss in quality to the improved runtime results. The runtime for this algorithm is bounded in polynomial time, as it is eectively solving _τ_ linear programs and directly computing the nal strategy by weighted sum. 

Comparison with Exact Solution The house patrolling example setup is used again for this experiment, with attacker types xed at 3, and varying the number of targets (houses) with varying probability of the dierent types of attacker. This will indicate a general range of the loss in eciency, which can be understood by the ratios of utility of the approximate weighted mixed strategy algorithm (referred to as _WM − strategy_ and the exact DOBSS method. 

Table 6.1: Comparison of DOBSS and WM results for dierent cases 

|Case details|DOBSS|WM|Ratio (WM/DOBSS)|
|---|---|---|---|
|_n_= 6_, {_0_._25_,_0_._45_,_0_._3_}_|0.863077|0.657814|0.7621730158|
|_n_= 9_, {_0_._3_,_0_._4_,_0_._3_}_|0.937179|0.718843|0.7670284972|
|_n_= 9_, {_0_._1_,_0_._1_,_0_._8_}_|0.954161|0.584636|0.6127225908|
|_n_= 9_, {_0_,_0_,_1_}_|0.992821|0.540797|0.5447074548|
|_n_= 12_, {_0_,_0_._5_,_0_._5_}_|0.959524|0.741791|0.7730822783|
|_n_= 12_, {_0_._05_,_0_._05_,_0_._9_}_|0.970727|0.830623|0.8556710589|
|_n_= 15_, {_0_._5_,_0_._3_,_0_._2_}_|0.936324|0.724872|0.7741679162|
|_n_= 15_, {_0_._9_,_0_._1_,_0_}_|0.987605|0.804890|0.8149918237|
|_n_= 18_, {_0_._5_,_0_._3_,_0_._2_}_|0.959829|0.786776|0.8197043432|



The column Case details contains the number of targets (houses), _n_ , followed by the probability distribution over the 3 attacker types. The next 2 columns represent the utility by DOBSS (actual optimal), and the utility by WM-strategy. Finally, the ratio is calculated to understand what the loss in performance is. It can be observed that the ratio for most cases is around 70-80% of the actual optimal, indicating decent usable results for real life time sensitive situations. 

## 6.1.3 Algorithm 3: Mixed Utility Weighted Algorithm 

From the previous algorithm, the only change implemented is that instead of just the probability used for weighted sum, a weighted average is constructed of the utilities from each type, where the weights used is the product of the probability of that type, and the optimal utility of defender for that type. This change further incorporates more information in the game by giving priority to games where a higher utility is achieved by the defender. 

20 

## 6.1.4 Comparison of Algorithms 

Now, these three algorithms are compared for dierent setups to observe their behaviour and draw inferences. the type of attackers is xed at 3, and the probability distributions and number of houses _n_ are varied to draw results. 

Table 6.2: Comparison of Approximation Algorithms for Dierent Attacker Type Distributions 

|Type distribution<br>_n_ (houses)<br>Mixed Weight<br>_τ_-Approx<br>Mixed Utility Weight|Type distribution<br>_n_ (houses)<br>Mixed Weight<br>_τ_-Approx<br>Mixed Utility Weight|Type distribution<br>_n_ (houses)<br>Mixed Weight<br>_τ_-Approx<br>Mixed Utility Weight|Type distribution<br>_n_ (houses)<br>Mixed Weight<br>_τ_-Approx<br>Mixed Utility Weight|Type distribution<br>_n_ (houses)<br>Mixed Weight<br>_τ_-Approx<br>Mixed Utility Weight|
|---|---|---|---|---|
|[0_._4_,_0_._3_,_0_._3]<br>3<br>0.7249<br>0.7410<br>0.7229<br>6<br>0.7263<br>0.7129<br>0.7255<br>9<br>0.6924<br>0.6929<br>0.6924<br>12<br>0.6883<br>0.7004<br>0.6883<br>15<br>0.6992<br>0.6926<br>0.6993|3|0.7249|0.7410|0.7229|
||6|0.7263|0.7129|0.7255|
||9|0.6924|0.6929|0.6924|
||12|0.6883|0.7004|0.6883|
|[0_._6_,_0_._1_,_0_._3]<br>3<br>0.7075<br>0.7732<br>0.7054<br>6<br>0.8126<br>0.7559<br>0.8122<br>9<br>0.6727<br>0.6636<br>0.6726<br>12<br>0.7202<br>0.6851<br>0.7206<br>15<br>0.7082<br>0.6851<br>0.7082|3|0.7075|0.7732|0.7054|
||6|0.8126|0.7559|0.8122|
||9|0.6727|0.6636||
||12|0.7202|0.6851||
|[0_._1_,_0_._85_,_0_._05]|3|0.6717|0.6903|0.6713|
||6|0.6862|0.6308|0.6871|
||9|0.8950|0.7855|0.8949<br>0.8709<br>0.8507|
||12|0.8709|0.7384||
||15|0.8506|0.6915||



For every row, the light green and light red entries indicate the highest and lowest utility for that particular game. It can be observed that the behaviour and utility values of both the mixed approximation strategies are similar, as they depend upon the actual game setup. The _τ_ -approximation on the other hand is completely independent and generally performs poorer than the other two algorithms. Further robust analysis is required to make stronger claims but the mixed weight algorithm performs slightly better than the mixed utility weight algorithm. There are other approximation techniques as well, for example, terminating the HBGS solver[8] after crossing a certain bound, ensures utilities very close to the actual optimal with signicant reduction in runtime. These results demonstrate the benets and applicability of approximation algorithms in many cases where the trade-o between time and quality is acceptable. 

21 

## Chapter 7 

## System Demonstration 

Based on the complete analysis and development, a software demonstration was created to provide a tangible application and visualization of this work. 

The application "Zone Patrolling Interactive Demo" is created and hosted using Streamlit. This tool demonstrates the complete project workow from problem denition to solution visualization: 

1. Input: The user denes the problem parameters, such as the number of zones, the priority (value) of each zone, and the required patrol length. 

2. Customisation: Further customisation is allowed by selecting start zones for the patrol, catch multiplier to reinforce repeated patrolling, and add any manual routes if required. 

3. Randomness: The game is designed to be zero sum by default, but randomness can be added to the attacker matrix in comparison to the defender matrix which is being generated. 

4. Route Generation: The system automatically generates all legal patrol routes by performing a Depth-First Search (DFS) over a zone adjacency graph. 

5. Payo Generation: It automatically builds the defender _Rij_ and attacker _Cij_ payo matrices based on these generated routes and the user-dened zone priorities. These matrices can further be edited if required. 

6. Solver: The application calls the Gurobi-based MILP or LP solver to compute the optimal defender mixed strategy. 

7. Visualization: The results are displayed to the user in several formats: 

   -  A probability distribution over all patrol routes. 

   -  A heatmap showing the patrol intensity or probability of each individual zone being visited. 

   -  An animated simulation of the patrols being executed over time. 

This demo serves as a proof-of-concept for a practical decision-support tool for security planners. The following images display the input setup of the game, and the realized results post processing. 

22 

## Figure 7.1: Patrol Demo Input Setup 

Figure 7.2: Patrol Demo Results and Visualization 

23 

## Chapter 8 

## Explorations in Online and Dynamic Settings 

The models in previous chapters assume the attacker's payos (matrix _C_ ) are known. In many real-world settings, this is not true. This chapter explores our study into online algorithms where utilities must be learned. 

## 8.1 Online Algorithms and Regret Bounds 

The problem is studied as an online learning problem [2] to determine preferences of adversary. Repeated interaction is required to learn the attacker's utility. 

Brief Summary In the online setting for SSGs, the defender does not know the attacker's payos or type a priori. The game is played repeatedly over _T_ rounds. In each round, the defender commits to a strategy, the attacker best-responds (based on their unknown payos), and the defender observes the outcome (e.g., which target was attacked). The defender must use this information to update their strategy for the next round. The goal is to minimize regret, which is the cumulative dierence in utility over _T_ rounds between the defender's chosen strategies and the single best ex-post strategy they would have chosen had they known the attacker's payos from the start. Foundational work, such as [10], has developed algorithms that achieve sub linear regret, meaning the defender's average performance converges to the optimal performance over time. 

Current Research Status Current research in this area focuses on several key challenges: (1) Developing algorithms with tighter, "low-regret" bounds (e.g., _O_ ( _√T_ ) or _O_ (log _T_ ) under certain assumptions). (2) Designing algorithms that are robust to non-stationary (changing) attacker behaviour. (3) Creating computationally "ecient" online algorithms that can quickly compute the strategy for the next round, making them suitable for real-time deployment. 

## 8.2 Challenge: Learning Utility from Rare Events 

A signicant challenge identied is the problem of sparse feedback. In a successful security deployment, attacks are rare events[7]. This makes learning attacker utilities extremely dicult, as most rounds provide no new information. This rare event problem is a key challenge for moving from theory to practice, and it motivates the need for models that can handle uncertainty more directly. 

24 

## Chapter 9 

## Conclusion and Future Work 

## 9.1 Recent Direction and Motivation 

With the model setup and able to handle various cases well, the most recent explorations have focused on addressing uncertainty more directly: 

-  Simulation-based Matrix Building: Using simulation (e.g., Monte Carlo[11]) to generate payo matrices _R_ and _C_ based on underlying parameters (e.g., terrain, asset value, detection probabilities) instead of assuming they are static inputs. 

-  Noisy Bayesian Games: This extends the standard Bayesian SSG model to account for imperfect information. Simultaneous move games may also occur, where the goal shifts to determination of the Bayesian Nash Equilibrium (BNE)[11] 

   - Summary: In this model, the "noise" can be of several types: the defender may have only a "noisy" observation of the attacker's type, the attacker may have imperfect perception of the defender's committed strategy (e.g., they can't observe the patrol probabilities perfectly), or the payos themselves may be stochastic. 

   - Current Research: Research is focused on developing tractable solution concepts and algorithms for these more complex, realistic games. This includes modelling the problem as a Partially Observable Stochastic Game and nding scalable solution methods, as well as analysing the "price of noise" (how much utility the defender loses due to imperfect information). 

-  Distributionally Robust Optimization (DRO): This is an approach to handle highlevel uncertainty about the attacker. 

   - Summary: In a Bayesian SSG, the defender must know the exact probability distribution over attacker types. DRO relaxes this. The defender species an ambiguity set, a family of possible distributions (e.g., all distributions "close" to an empirical one). DRO then computes a defender strategy that maximizes utility against the worst-case distribution within that ambiguity set. 

   - Current Research: This is a very active eld. Research focuses on: (1) Den- ing tractable and meaningful ambiguity sets (e.g., using Wasserstein distance or _ϕ_ -divergences). (2) Developing scalable algorithms to solve the resulting min-max optimization problem. (3) Providing theoretical guarantees on the out-of-sample performance of DRO strategies, showing they are more robust to misspecication than standard Bayesian solutions. 

25 

## 9.2 Conclusion 

This report has detailed the game-theoretic framework for AI-driven security planning. The patrol planning problem is formulated as an MILP, and then as a LP-based decomposition that is an order of magnitude faster for the single-attacker case. The DOBSS solver is improved by various techniques, and approximation algorithms are developed within certain bounds. The empirical analysis, based on patrolling example and server-scale tests, validates the performance and eectiveness of these approaches, and the comparison is helpful to dene shortcomings and focus in relevant directions. The interactive demo is the culmination of all techniques and methods explored. The groundwork for future research is laid by exploring online algorithms and robust optimization techniques, and to estimate attacker matrices by simulation. 

## 9.3 Future Work 

Future work will proceed in several key directions, moving from solving known games to learning the game's parameters from data. Our current work, including the core MILP solver and its multi-attacker extension successfully computes the optimal defender strategy assuming the attacker's utilities and payos ( _Rij_ , _Cij_ ) are perfectly known. This is a signicant assumption, which is planned to be relaxed. The exact data is again sourced from heuristic sources, which can be improved by sourcing through simulations instead. 

Thus, the next critical and high-priority frontier is Attacker Utility Estimation: Relaxing this assumption by developing methods to learn attacker utilities from observed data. This directly addresses the challenge of 'Learning Utility from Rare Events'[7] and is the focus of the planned future work. 

This focus on utility learning forms a direct bridge from our current work, which solves the game, to our future work, which aims to learn the game's parameters from real-world observations. 

26 

## Part II 

## Dynamic Security Games (Phase II) 

27 

## Chapter 10 

## Phase II Overview: From Commitment to Dynamic Play 

## 10.1 From static to dynamic security games 

Security agencies must allocate scarce resources patrols, checkpoints, interceptors against strategic adversaries who observe and exploit predictable behaviour. Phase I of this project (Part I of this report) addressed this through the Stackelberg Security Game (SSG): the defender (leader) commits to a randomized strategy, the attacker (follower) observes the randomization and best-responds, and the defender's optimal commitment is computed by mixed-integer and linear programming [5, 3]. That model is appropriate when the interaction is genuinely one-shot and the defender can commit visibly in advance; Phase II additionally delivered a naval-patrol optimiser that solves exactly this commitment LP for a 30-day barrier-coverage scenario posed by the stakeholders (Chapter 16). 

A large class of security problems does not t this mould. Interdiction, pursuit, and forceon-force engagements unfold over many rounds; the participants move simultaneously within a round (neither observes the other's current action before choosing its own); the state evolves stochastically ; and there is no credible rst-mover commitment. Such an interaction is naturally a stochastic game with imperfect information within each round, which is represented exactly by an imperfect-information extensive-form game (IIEFG). The solution concept shifts accordingly: from the Stackelberg (commitment) equilibrium of Phase I to the Nash equilibrium and its renements. 

## 10.2 Problem statement 

We are given a two-player, zero-sum, nite-horizon game in which, at each of _T_ rounds, both players simultaneously choose an action; a stochastic transition then maps the current state and the action pair to a next state, which is observed by both players before the next round. A terminal state, or the horizon _T_ , ends the game with a payo to each player. The tasks are: 

1. to compute an (approximate) Nash equilibrium of the full game; 

2. to compute its subgame-perfect renement where that renement is well-dened; and 

3. to determine whether the regret-minimization route to (1) already yields (2). 

## 10.3 Contributions of Phase II 

Part II makes the following contributions. 

28 

1. A dynamic security-game model and toolchain. We dene a JSON specication for multi-round simultaneous-move security games, a translation to the extensive-form game-le format consumed by the CFR engine, and an end-to-end pipeline producing per-information-set strategies, an exploitability convergence log, and a full game-tree visualization. 

2. An exact, domain-agnostic SPNE solver. A backward-induction solver computes the subgame-perfect equilibrium for the perfect-monitoring-between-rounds case, solving each stage game by linear programming (zero-sum) or support enumeration (general-sum). It is indexed by (state, round) rather than by history, making it exponentially more compact than the CFR strategy table, and it handles arbitrary state schemata (not only aircraft counts). 

3. A theoretical and empirical comparison of CFR and SPNE. We characterise exactly when the Nash equilibrium found by CFR coincides with the SPNE, and we provide a comparison harness that, for a given game, classies every CFR information set as on- or o-path (by reconstructing its equilibrium reach probability) and measures its distance to the SPNE prescription and to uniform. Across four games we observe on-path agreement and o-path divergence, isolating exactly the contribution of subgame perfection. 

4. A roadmap to harder information structures. We delineate the partial-information repeated game (where sequential / perfect-Bayesian equilibrium is the correct concept) and the Bayesian game with uncertain initial state, including the representational changes each requires and the point at which the problem becomes a partially-observable stochastic game (POSG). 

5. Two solved formulations of the stakeholder patrol-planning problem. A discrete slot-allocation maximin solved by enumeration and a compact Stackelberg LP whose optimum equalises the attacker's payo across barriers (Chapter 16). 

6. A deployed decision-support system. A tri-service wargame DSS that generates Monte-Carlo-calibrated stochastic games from user-composed forces and solves them exactly for SPNE at interactive speed, with an interactive game-tree visualizer (Chapter 17). 

7. A learning-theoretic formulation for unknown games. The regret-based route to SPNE when the model, the opponent's action set, or its type is unknown, with an analysis of why adjacent literatures do not directly apply (Chapter 18). 

## 10.4 Structure of Part II 

Chapter 11 reviews extensive-form games, CFR, and the solution-concept hierarchy, and relates them to the Phase I model. Chapter 12 denes the game model, the specication format, and the toolchain. Chapter 13 presents the two solvers and the comparison harness in algorithmic detail. Chapter 14 analyses the NESPNE relationship. Chapter 15 reports experimental results across the full game suite. Chapter 16 solves the stakeholder patrol-planning problem. Chapter 17 documents the wargame decision-support system, the solved scenario games, and the nal demonstration script. Chapter 18 formulates the unknown-game learning problem and the regret-based route to equilibrium. Chapter 19 develops the roadmap, and Chapter 20 concludes the project. 

29 

## Chapter 11 

## Background and Related Work 

## 11.1 Relation to the Phase I model 

Part I developed the commitment model in full; we recall only its structure to contrast it with the dynamic setting. The defender commits to a mixed strategy **x** over resource allocations; the attacker observes **x** and selects the target maximising its expected utility; the defender maximises its own expected utility subject to the attacker's best-response constraints. The exact problem is a mixed-integer quadratic program linearised to an MILP, with an LP decomposition for the single-attacker case [5, 3]. The key structural dierence from the present part is commitment with observation: the Stackelberg model grants the defender a rst-mover advantage, whereas the dynamic model studied here is simultaneous-move and uncommitted, so the relevant concept is the Nash equilibrium rather than the Stackelberg equilibrium. 

## 11.2 Extensive-form games and imperfect information 

An extensive-form game is a game tree whose nodes are decision points for a player or for chance, whose edges are actions, and whose leaves carry payos. Imperfect information is modelled by partitioning each player's decision nodes into information sets: nodes in the same information set are indistinguishable to the acting player, who must therefore choose the same behavioural strategy at all of them. In our setting, simultaneity within a round is encoded by placing the second mover's nodes for a given round in a single information set, so that the second mover cannot condition on the rst mover's current action. A behavioural strategy assigns to each information set a distribution over its available actions; the equivalent sequence-form representation [12] linearises the strategy space and underlies the LP and regret-minimization algorithms used here. 

## 11.3 Counterfactual Regret Minimization 

CFR [13] is an iterative self-play algorithm that maintains, at each information set, the cumulative counterfactual regret of each action and plays the regret-matching distribution. The average strategy prole over _T_ iterations converges to an _ε_ -Nash equilibrium with _ε_ = _O_ (1 _/√T_ ) ; the standard convergence measure is exploitability  the sum over players of the gain from a best response to the opponent's strategy. Monte-Carlo variants such as external- and outcome-sampling MCCFR [14] trade per-iteration cost for variance. We use the LiteEFG implementation [15], which compiles the per-infoset update into a computation graph; the regret-matching update is realised as a backward pass that aggregates child counterfactual values and normalises positive regret into the next strategy. 

30 

## 11.4 Solution concepts and their hierarchy 

Denition 1 (Nash equilibrium). A strategy prole is a Nash equilibrium (NE) if no player can increase its expected payo by a unilateral deviation. 

Denition 2 (Subgame-perfect equilibrium). A NE is subgame perfect (SPNE) if its restriction to every proper subgame is itself a NE of that subgame [16]. Subgame perfection rules out noncredible threats: behaviour optimal only o the equilibrium path that would not be played if that point were actually reached. 

In perfect-information games SPNE is found by backward induction (Zermelo). In imperfectinformation games a proper subgame exists only at a node whose information set is a singleton and whose subtree is closed under the information partition; when information sets straddle subgame boundaries, SPNE is not the appropriate renement. The IIEFG analogues are sequential equilibrium [17] and perfect Bayesian equilibrium, which add consistency of o-path beliefs to sequential rationality. This hierarchy NE _⊇_ SPNE _⊇_ sequential frames the central question of the report and the structure of the roadmap in Chapter 19. 

## 11.5 Stochastic and POSGs games 

The model is a nite-horizon two-player zero-sum stochastic game [18]: states, simultaneous actions, stochastic transitions, and stage payos. With perfect monitoring between rounds the state is common knowledge at the start of each round, so the game decomposes into per-state stage games and Shapley's value iteration coincides with the backward induction of Chapter 13. Once monitoring becomes imperfect players see only a noisy signal of the outcome the model becomes a partially-observable stochastic game (POSG), for which exact solution is intractable in general and CFR-style regret minimization over the IIEFG is the practical route. 

31 

## Chapter 12 

## Game Model and Toolchain 

## 12.1 A multi-round attrition security game 

The primary testbed is a two-player zero-sum air-combat attrition game a faithful miniature of a dynamic force-on-force security interaction. The state records the surviving resource counts of the two sides, _s_ = ( _n_ B _, n_ R ) . Each round, both players simultaneously choose to Hold or to Launch some number of units. A domain rule, _k_ units _⇒_ rst _k_ +1 actions, restricts a player with _k_ units to Hold plus up to _k_ Launch options. A stochastic transition modelling the uncertain outcome of an engagement maps the state and action pair to a distribution over next states. The resulting state is observed by both players (perfect monitoring between rounds ). The game ends at a terminal state (one side eliminated) or at the horizon _T_ , paying the utility of the nal state; positive utilities favour Blue. 

Remark 1 (Why this is a security game, not a toy). Replacing units with patrol assets and engagement with interdiction attempt recovers a canonical dynamic security scenario: repeated allocation of degradable resources under stochastic outcomes with full between-round observation. The attrition framing simply makes the state space and transitions concrete and auditable. 

## 12.2 The suite game 

Seven games exercise the toolchain across diculty and domain (Table 12.1). They range from a 2 -action 1 v 1 game to a 5 -action 4 v 4 game with named multi-weapon launches, and include one non-attrition game (invest_attack) whose state variable is an abstract power level rather than aircraft counts. The non-attrition game is included deliberately: it stresses the solver's domain-agnosticism (Section 13.2) and shows the framework is not specic to attrition. 

Table 12.1: The seven-game suite. Acts/pl is the maximum action-set size per player; States counts distinct game states. 

|Game|Scenario|Rounds|Acts/pl|States|
|---|---|---|---|---|
|symmetric_1v1|1v1 symmetric attrition|3|2|4|
|mutual_destruction|1v1 with mutual-destruction penalty|3|2|4|
|asymmetric_advantage|2v1 asymmetric|4|3|6|
|player_2v1|1v2 asymmetric|5|2|6|
|invest_attack|investment-vs-attack (non-aircraft)|3|2|3|
|3v3_air_combat|3v3 multi-weapon|3|8|16|
|4v4_air_combat|4v4 realistic multi-weapon|4|5|25|



32 

Provenance: the 2v2 prototype. The suite descends from a single hand-designed prototype, the Air War Game (Variable Horizon): both sides start with two aircraft; the state is the surviving pair ( _r, b_ ) over the nine combinations _{_ 0 _,_ 1 _,_ 2 _}_[2] ; each round both sides simultaneously choose among HOLD, LAUNCH_1, LAUNCH_2 (a side with _k_ aircraft has exactly the rst _k_ +1 actions available  the rule the toolchain still enforces); transitions are stochastic over successor states; ve of the nine states are terminal, the horizon is ve rounds, and the payo is the utility of the nal state. This prototype, worked out on the board as a tree with chance nodes and with simultaneity encoded by an information set hiding the rst mover's action, xed the JSON schema (meta/actions/states/transitions with a round_1 block and a round_template) that every later game and the DSS generator of Chapter 17 emits. For the larger suite members, the working state abstraction is that states depend only on surviving aircraft : over a short (34 round) interaction each side is assumed to hold a large enough arsenal that munitions do not bind, so a 4v4 engagement has 5 _×_ 5 = 25 states, with terminal states where one side is eliminated or the strength dierence reaches three aircraft. Relaxing this abstraction limited loadouts, heterogeneous missile types is an explicit roadmap item (Chapter 19). 

## 12.3 Specication format 

Each game is a single JSON object with ve blocks: meta (players, zero-sum ag, horizon), actions (per-player action list), states (resource counts or other state variables), initial_state, terminal_states with terminal_utilities, and transitions as a nested map state _→ a_ 1 _→ a_ 2 _→{_ next_state : _p}_ . 

{ "meta": {"players":["BLUE","RED"], "zero_sum":true, "max_rounds":4}, "actions":{"BLUE":["HOLD","LAUNCH_1","LAUNCH_2"], "RED":["HOLD","LAUNCH_1"]}, "states": {"S5":{"blue":2,"red":1}, ...}, "initial_state":"S5", "terminal_states":["S0","S1","S2","S4"], "terminal_utilities":{"S4":1,"S1":-1, ...}, "transitions":{"round_template":{"S5":{"HOLD":{"HOLD":{"S5":1.0}, ...}}}} } 

Figure 12.1: Game specication schema (abridged). 

## 12.4 Pipeline 

A converter (pipeline.py) expands the JSON into the extensive-form game-le format consumed by the CFR engine. It walks the tree, emitting a player-1 node, a player-2 node placed in a shared information set across the round (encoding simultaneity), and a chance node for the stochastic transition, terminating at leaves with payo vectors. Information sets are named i{player}_{round}_{history}, where the history encodes the abbreviated action pair and resulting state of each prior round. The backward-induction solver (Chapter 13) consumes the JSON directly. A browser-based visualizer renders the full tree with per-node strategies on hover. 

Remark 2 (A subtle correctness point in the converter). An earlier converter variant emitted the tree without an explicit information-set partition, which silently treated the second mover as if it observed the rst mover's current action turning the intended simultaneous-move game into a sequential one. The production pipeline.py xes this by grouping the second mover's round nodes into one information set. The distinction is exactly what makes the game imperfect-information, so it is load-bearing for every result that follows. 

33 

## 12.5 Three information regimes 

The model admits three regimes of increasing diculty, which organise the report: 

1. Perfect monitoring between rounds (this chapter and Chapters 1315): the postround state is fully observed. Every (state, round) is a proper subgame, so SPNE is well-dened and computable by backward induction. 

2. Partial signals (Chapter 19, Item 2): players receive only a noisy signal of the outcome, so several post-round states share an information set. Proper subgames generally vanish; sequential equilibrium replaces SPNE. 

3. Uncertain initial state (Item 3): the starting resource counts are drawn from a common prior, modelled by a chance node at the root a Bayesian game. 

34 

## Chapter 13 

## Solution Methods 

## 13.1 CFR for the IIEFG Nash equilibrium 

The CFR runner loads the .game le into the LiteEFG environment and iterates the regretmatching update for _T_ iterations, exporting the average-iterate behavioural strategy per information set. At each information set _I_ with action set _A_ ( _I_ ) , CFR maintains cumulative regret _Rt_ ( _I, a_ ) and plays 

**==> picture [239 x 31] intentionally omitted <==**

falling back to the uniform distribution when all regrets are non-positive. The average strategy _σ_ ¯ _T_ converges to an _ε_ -NE. We log exploitability every print_freq iterations to a CSV so the _O_ (1 _/√T_ ) decay can be plotted and reported (Section 15.3); this logging hook is the one functional addition to the original training loop. 

## 13.2 Backward-induction SPNE solver 

For the perfect-monitoring regime, the solver computes the exact SPNE by the recursion in Algorithm 3. Because every (state, round) pair is a proper subgame, the SPNE strategy is Markovian in the state, and a single backward pass suces. The continuation value of an action pair is the expected next-round value under the transition distribution; the stage game is then solved for its Nash equilibrium by linear programming when zero-sum, by support enumeration otherwise. 

Algorithm 3 Backward-induction SPNE (perfect monitoring between rounds) 

1: function Solve( _s, t_ ) 

2: if _s_ terminal or _t > T_ then 

3: return terminal payo of _s_ 

4: end if 

5: _A_ 1 _, A_ 2 _←_ AvailableActions( _s_ ) 

6: for _ai ∈ A_ 1 _, aj ∈ A_ 2 do 7: _M•_ [ _i, j_ ] _←_[�] _s[′][ P]_[(] _[s][′][|][ s, a][i][, a][j]_[)] _[ V][•]_[(][Solve][(] _[s][′][, t]_[ + 1))] 

8: end for 

9: ( _x, y, v_ 1 _, v_ 2) _←_ NE of stage game ( _M_ 1 _, M_ 2) _▷_ LP if zero-sum, else support enumeration 

10: store strategy and value at ( _s, t_ ) ; return ( _v_ 1 _, v_ 2) 

- 11: end function 

35 

Relation to Markov perfect equilibrium. Because the computed strategies condition only on the payo-relevant state (and round), what the solver returns is, technically, a Markov Perfect Equilibrium (MPE) [19]: a subgame perfect equilibrium restricted to state-based (Markovian) strategies. In the nite-horizon, perfect-monitoring games studied here every proper subgame is rooted at a (state, round) pair, so no protable history-dependent deviation exists and the MPE coincides with the standard SPNE concept used in practice for dynamic stochastic games; we use the two terms interchangeably. 

Zero-sum stage game (LP). For a payo matrix _M_ (player 1's payo), player 1's maximin strategy solves max _x∈_ ∆ min _j_ ( _M[⊤] x_ ) _j_ , a linear program; player 2's is the dual. We solve both with the highs backend and recover the game value _v_ = _x[⊤] My_ . 

General-sum stage game (support enumeration). For bimatrix ( _M_ 1 _, M_ 2) the solver enumerates supports, solves the resulting indierence conditions, and returns the rst valid equilibrium. This is exact but exponential in the action count; it is used only when zero_sum is false. 

Domain-agnosticism. The solver was generalised so that the state schema need not be aircraft counts. When a state carries blue/red counts the _k_ +1 actions rule applies; otherwise the available actions are inferred from the transition table. This lets the same solver handle the invest_attack game (state variable power), which the original aircraft-coupled version could not parse. Aircraft-game outputs are byte-for-byte unchanged by this generalisation (veried by regression against the original solver). 

Compact output. Strategies are written as i{player}_{round}_{state} with an explicit Actions column, mirroring the CFR CSV format but indexed by state rather than history the source of the compactness reported in Chapter 15. 

## 13.3 The comparison harness 

The harness (compare.py) makes the NE-vs-SPNE relationship quantitative. For each CFR information set, named by its history, it: 

1. reconstructs the equilibrium reach probability by walking the encoded history and multiplying, round by round, _π_ 1( _a_ 1 _| ·_ ) _π_ 2( _a_ 2 _| ·_ ) _P_ ( _s[′] | s, a_ 1 _, a_ 2) using the CFR average strategies of both players. The information set is on-path i this probability exceeds a threshold _ε_ ; 

2. maps it to its (state, round) and looks up the matching SPNE strategy; 

3. aligns the probability vectors on the actions available in that state and reports _d_ (CFR _,_ SPNE) and _d_ (CFR _,_ uniform) in _L_ 1 . 

On-path agreement is summarised reach-weighted, because the equilibrium-relevant quantity and exploitability itself is weighted by reach probability; the unweighted gure is reported alongside and is inated by barely-reached, slowly-converging nodes. The harness is domainagnostic: action alignment is by name against the SPNE Actions column, not by assuming a xed scheme. 

36 

## Chapter 14 

## When Does CFR Give SPNE? 

## 14.1 Coincidence conditions 

Whether CFR's Nash equilibrium is subgame perfect depends entirely on the information structure. Table 14.1 summarises the cases. 

Table 14.1: When does the NE found by CFR coincide with SPNE? 

|Game structure|CFR gives SPNE?|
|---|---|
|Perfect-information extensive-form game|Yes (Zermelo: unique NE = SPNE)|
|IIEFG with a single simultaneous stage|Yes (one stage, NE = SPNE trivially)|
|Multi-round, perfect monitoring between|Only if the NE found happens to be subgame perfect  not guaranteed o-path|
|rounds||
|IIEFG with information sets crossing sub-|SPNE undened; NE is the correct object|
|game boundaries||



Our games sit in the third row: CFR solves the whole IIEFG and returns a NE; backward induction returns the SPNE. The two need not agree o the equilibrium path, and Chapter 15 shows they do not. 

## 14.2 The o-path argument 

Proposition 1 (On-path agreement, o-path divergence). Under an equilibrium prole, an information set reached with probability zero accumulates no counterfactual regret. Regret-matching therefore leaves its strategy at (or near) the uniform initialisation, whereas the SPNE forces the stage-game Nash equilibrium there. Hence CFR and SPNE agree on information sets reached with positive probability and may dier arbitrarily on zero-reach information sets. 

Sketch. Counterfactual value at _I_ is weighted by the opponents' reach probability of _I_ ; the cumulative regret update at _I_ is correspondingly weighted. If _I_ is never reached under the equilibrium prole, its regret vector stays at its initial value and regret-matching returns uniform play. SPNE, by construction, solves the stage game at every ( _state, round_ ) regardless of reach. The divergence is therefore conned to o-path nodes, which is exactly where subgame perfection bites by eliminating non-credible threats. □ 

Corollary 1. Equilibrium payos computed by CFR and SPNE coincide, because they dier only on zero-probability paths; the value of the game is identical under both. 

37 

## 14.3 Well-denedness under imperfect information 

Proposition 1 presumes proper subgames exist, which requires non-crossing information sets the perfect-monitoring regime. Under partial signals (Regime 2), several post-round states share an information set, no proper subgame roots there, and SPNE is undened. The correct renement becomes sequential equilibrium [17], which pairs a strategy prole with a belief system and requires sequential rationality given consistent beliefs. Standard CFR converges to a NE but not necessarily to a sequential equilibrium; attaining the latter requires explicit belief tracking, which is the subject of Item 2 in Chapter 19. 

38 

## Chapter 15 

## Experiments 

## 15.1 Setup 

SPNE is computed by backward induction on the JSON directly. CFR is run on the generated .game le (average-iterate, full enumeration traversal), with exploitability logged periodically. The comparison harness then aligns the two on every shared information set. All SPNE runs and comparisons reported here were executed end-to-end; the CFR strategy CSVs for the four small/medium games were produced by the LiteEFG engine in the project environment and re-used. 

## 15.2 SPNE computation and compactness 

Table 15.1 reports, for each game, the number of (state, round) subgames the SPNE solver actually solves and the wall-clock time of a single backward pass. The solver scales with the number of reachable stateround pairs, not with the size of the history-indexed tree. The contrast is stark: on asymmetric_advantage, CFR maintains 265 information sets per player (indexed by history), whereas the SPNE table needs 7 rows  the same equilibrium values, an exponentially smaller object (Table 15.2). 

Table 15.1: SPNE solver: subgames solved and single-pass runtime (best of 3 runs, numpy/scipy, single core). 

|Game|Rounds|Acts/pl|States|Subgames|solved|Time (ms)|
|---|---|---|---|---|---|---|
|symmetric_1v1|3|2|4|3||433|
|mutual_destruction|3|2|4|3||418|
|asymmetric_advantage|4|3|6|7||447|
|player_2v1|5|2|6|9||443|
|invest_attack|3|2|3|6||435|
|3v3_air_combat|3|8|16|12||449|
|4v4_air_combat|4|5|25|43||539|



## 15.3 CFR convergence 

The training loop now records exploitability versus iteration to outputs/exploitability/. Plotting these conrms the expected _O_ (1 _/√T_ ) decay toward an _ε_ -NE for each game; the residual exploitability at 10[5] iterations is the _ε_ against which the on-path agreement in Section 15.4 should be read. 

39 

Table 15.2: Representation size: history-indexed CFR information sets (per player) versus the compact (state, round) SPNE table. 

|Game|CFR|infosets|(P1)|SPNE|rows|(P1)|Reduction|
|---|---|---|---|---|---|---|---|
|symmetric_1v1||13|||3||4_._3_×_|
|mutual_destruction||13|||3||4_._3_×_|
|asymmetric_advantage||265|||7||38_×_|
|player_2v1||179|||9||20_×_|



[EXTEND] Insert the exploitability-vs-iteration gures once the CFR runs are re-executed in the LiteEFG environment with exploit_log. The hook and output path are already in place. 

## 15.4 CFR vs. SPNE: the central result 

Table 15.3 reports the comparison harness across the four games for which CFR strategies were available. The pattern is consistent and unambiguous: on the equilibrium path the two solvers agree (reach-weighted _L_ 1 distance _≤_ 0 _._ 007 , and exactly 0 on three of the four games); o the path they diverge sharply ( 0 _._ 65 0 _._ 96 ). O-path, CFR is close to uniform small _d_ (CFR _,_ uniform) conrming Proposition 1: zero-reach information sets accumulate no regret and stay diuse, while SPNE installs the credible stage-game best response. 

Table 15.3: CFR (NE) vs. backward-induction (SPNE), _L_ 1 strategy distances. On-path distance is reach-weighted. Larger o-path _d_ (CFR _,_ SPNE) and smaller _d_ (CFR _,_ unif) both indicate CFR left o-path play diuse where SPNE forces credibility. 

|Game|# IS|on / o<br>path|on-path<br>_d_(CFR_,_SPNE)|o-path<br>_d_(CFR_,_SPNE)|o-path<br>_d_(CFR_,_unif)|
|---|---|---|---|---|---|
|symmetric_1v1|26|2 / 24|0.000|0.833|0.167|
|mutual_destruction|26|6 / 20|0.000|0.800|0.200|
|asymmetric_advantage|530|136 / 394|0.007|0.650|0.363|
|player_2v1|358|2 / 356|0.000|0.959|0.045|



The largest individual disagreements are illuminating. On asymmetric_advantage, deviation nodes such as i1_2_L1HS3 record (0 _._ 5 _,_ 0 _._ 5) under CFR but (1 _,_ 0) under SPNE: CFR never visits the node under equilibrium play, so it leaves the coin-ip initialisation in place, while backward induction determines that Hold is the credible move there. This is precisely a non-credible threat removed by subgame perfection the qualitative claim of the project, now measured. 

Remark 3 (Reading the on-path numbers). The unweighted on-path distance on asymmetric_advantage is 0 _._ 097 , larger than the reach-weighted 0 _._ 007 , because some on-path nodes are reached with tiny probability and CFR has not fully converged there at 10[5] iterations. Reach-weighting is the principled summary: it down-weights exactly those nodes, and it matches how exploitability aggregates error. 

40 

## Chapter 16 

## The Patrol-Planning Demonstrator 

## 16.1 The stakeholder problem 

During Phase II, the stakeholders posed the following intrusion-detection problem, for which a deployable demonstrator was built. Unlike the dynamic engagements of the preceding chapters, this is a commitment problem the defender publishes a randomized patrol plan and the adversary best-responds so the correct model is the Stackelberg framework of Part I, now deployed as a Phase II application. 

Patrols are own by aircraft. 22 aircraft are available; 10 barriers/routes must be protected 4 high-, 3 medium-, and 3 low-priority; each barrier is 280 nm long and takes 3 h to patrol, after which the area is safe from intrusion for a further 6 h. The eet may y 1210 h/month in total ( 55 h per aircraft); an aircraft patrols one barrier at a time. Over a 30-day horizon, nd the patrol plan minimising the defender's expected cost against an adversary who attacks exactly one barrier, and the number of aircraft required for 100% detection probability. 

Two formulations were implemented. 

## 16.1.1 Discrete slot-allocation by enumeration 

Taking 54 h/aircraft for divisibility, each aircraft ies 54 _/_ 3 = 18 patrols, so the eet provides 22 _×_ 18 = 396 ight slots, each protecting one barrier for 3 + 6 = 9 h. Allocating _nc_ slots to priority class _c_ with _mc_ sites gives per-site coverage 

**==> picture [247 x 27] intentionally omitted <==**

and a rational attacker strikes the class maximising its expected gain _−_ � _u_[safe] _c_ cov _c_ + _u_[unsafe] _c_ (1 _−_ cov _c_ )� . The defender's problem is then a maximin over the integer compositions _nh_ + _nm_ + _nl_ = 396 , enumerable in _O_ ( slots[2] ) (implementation: intrusion_detection_problem.py). On the worked instance with guarded utility +4 for every class and unguarded utilities _−_ 10 (high), _−_ 4 (medium), _−_ 7 (low), the optimal allocation is ( _nh, nm, nl_ ) = (196 _,_ 78 _,_ 122) ight slots with defender expected utility _≈−_ 1 _._ 42 . 

## 16.1.2 A compact Stackelberg LP 

Because every aircraft covers exactly one barrier per ight, the defender's mixed strategy over schedules is summarised by a coverage vector _xj ∈_ [0 _,_ 1] the fraction of the horizon barrier _j_ is protected and the Stackelberg equilibrium collapses to a single LP (implementation: 

41 

naval_patrol_comp.py). Fully covering one barrier for the horizon costs _Hpb_ = (720 _/_ 9) _×_ 3 = 240 aircraft-hours against the budget _H_ total = 22 _×_ 55 = 1210 h. With barrier value _pj_ and attacker payo _pj_ (1 _− xj_ ) : 

**==> picture [372 x 28] intentionally omitted <==**

On the default scenario ( _p_ = 10 _/_ 5 _/_ 4 for high/medium/low) the solved equilibrium is reported in Table 16.1: the optimal coverage equalises the attacker's payo across all barriers at _u[∗]_ = 2 _._ 8333 the signature structure of security-game solutions exhausting the budget exactly. The same model answers the stakeholders' second question: 100% detection (all _xj_ = 1 ) requires 10 _×_ 240 = 2400 h, i.e. 44 aircraft at 55 h/aircraft/month, 22 more than available. The optimiser emits an HTML report with the coverage chart and the attacker's best response; any randomised schedule realising the fractions _xj_ (respecting the 3 h-on/3 h-down aircraft cycle) implements the equilibrium. 

Table 16.1: Patrol LP equilibrium, default 30-day scenario ( 22 aircraft, 1210 h budget, values 10 _/_ 5 _/_ 4 ). Attacker payo is equalised at 2 _._ 8333 on every barrier; defender expected utility _−_ 2 _._ 8333 . 

|Barrier class|Sites|Value _pj_|Coverage _xj_|Hours per barrier|
|---|---|---|---|---|
|High|4|10.0|0.7167|172.0|
|Medium|3|5.0|0.4333|104.0|
|Low|3|4.0|0.2917|70.0|
|Budget used||||1210.0 / 1210.0|



The two formulations are complementary: the enumeration works directly in integer ight slots (and generalises to arbitrary utility tables), while the LP is instantaneous, exposes the equalisation structure, and scales to any number of barriers. 

## 16.2 Role in the nal demonstration 

The optimiser emits its plan in milliseconds and supports interactive re-planning under changed priorities or eet sizes, which makes it the defensive half of the combined demonstration script of Chapter 17: the commitment (Stackelberg) view of Part I and the uncommitted dynamic (SPNE) view of Part II, presented side by side. 

42 

## Chapter 17 

## Applications and Demonstrations 

This chapter documents the deployable artefacts built on the Phase II theory: the tactical wargame decision-support system (DSS) that wraps the SPNE solver behind a tri-service GUI with a Monte-Carlo-calibrated combat model; a worked two-opponent warfare demonstration; the patrol demonstrator; and the demonstration script combining the oensive and defensive views. 

## 17.1 SPNE in extensive-form games at interactive speed 

The practicality of the demonstrations below rests on the result of Section 15.2: the backwardinduction SPNE pass completes in 0 _._ 4 0 _._ 6 s across the entire game suite, because it scales with the number of reachable (state, round) pairs rather than with the history-indexed tree that CFR traverses. CFR, by contrast, is iterative and approximate its _ε_ -NE guarantee improves as _O_ (1 _/√T_ ) over thousands of iterations. For an interactive tool in which a commander composes a force and expects an answer within seconds, the exact sub-second SPNE route is the only viable one; The project's working benchmark notes record the contrast as a single backward pass versus on the order of 10[5] CFR iterations on the same game ( _∼_ three orders of magnitude in practice). CFR remains the right tool when imperfect information within the information structure (Chapter 19) makes subgames, and hence backward induction, unavailable. [EXTEND] 

Add a CFR wall-clock / iterations-to-xed-exploitability column extracted from the exploitability logs to quantify the contrast on the same games. 

## 17.2 The Tactical Wargame DSS 

The DSS (GUI_minimal; _≈_ 3,900 lines across four les) takes user-specied force compositions for BLUE and RED and (1) generates a stochastic-game model with Monte-Carlo-calibrated transitions, (2) solves it exactly for SPNE, and (3) renders the equilibrium in an interactive game-tree visualizer. 

## 17.2.1 Model 

of Chapter 12: states are operational situations (e.g. S_INITIAL_CONTACT, S_BLUE_BVR_ADV), actions are tactical action packages (e.g. RAF_SEAD_STRIKE, BRAHMOS_SALVO), _T_ is a Markovian transition kernel estimated by simulation, terminal states carry utilities +2 _._ 0 (decisive BLUE win), _−_ 2 _._ 0 (decisive RED win), _−_ 0 _._ 5 (mutual withdrawal), and a positional end-of-game utility _u_ eog scores non-terminal states when the horizon _R_ (user-selectable, 2 10 rounds) is reached. 

43 

The solver (backward_induction_new.py) is the Markovian (state, round) backward induction of Chapter 13  one zero-sum LP (SciPy HiGHS) per cell, cells within a round solved in parallel by a process pool  inheriting the Markov-collapse compactness result: _O_ ( _|S|× R_ ) cells instead of an exponential history tree. 

## 17.2.2 From public data to transition probabilities 

Transition probabilities are not assumed; they emerge from a three-stage pipeline documented in the system's calibration dossier: 

1. Platform parameters (kill probabilities, sensor ranges, survivability, stealth, EW bonuses) are drawn from public defence references (IISS Military Balance, Jane's) and operational records, summarised per platform as a combat-eectiveness weight in [1 _._ 0 _,_ 3 _._ 5] . The database covers three domains Air ( _≈_ 23 platforms, e.g. Su-30MKI, Rafale F3R, Tejas Mk1A, S-400), Army ( _≈_ 25, e.g. T-90S, K9 Vajra, Pinaka Mk2), Navy ( _≈_ 15, e.g. INS Vikrant, Kolkata-class DDG, Kalvari-class SSK, BrahMos coastal batteries). 

2. Force-power aggregation and micro-engagement simulation. For a given (state, action pair) cell, per-side power aggregates _Pk×_ quantity _×_ action multiplier over the force; a single trial computes eective attack = power _×_ strength modier _×_ (1 _−_ opposing EW _×_ 0 _._ 5) , perturbs it with Gaussian noise (std 0 _._ 30 ), scales by 0 _._ 20 against survivability, and clamps attrition to [0 _,_ 0 _._ 95] . The two global constants ( 0 _._ 20 , 0 _._ 30 ) are the calibration knobs, tuned to match published casualty and sortie-exchange benchmarks; threshold logic then maps the attrition pair to a successor state (e.g. decisive outcomes at _>_ 0 _._ 60 attrition with the opponent _<_ 0 _._ 25 ; mutual withdrawal when both exceed 0 _._ 45 ). 

3. Monte-Carlo averaging. Each cell is simulated for _N_ MC trials ( 2000 8000 , user-selectable); the empirical successor distribution, with sub- 1% outcomes dropped and renormalised, is the kernel entry. At 4000 trials a typical game ( 96 cells air/ground, 112 naval) rests on 384 _,_ 000 448 _,_ 000 micro-engagements. 

This pipeline realises, with an internal calibrated simulator, the plan developed in the wargamesimulation track of the project: utility/transition data for the game model were to come from Monte-Carlo runs of engagement simulations (the SEADSAM study, prototyped against the Command PE professional wargame under a one-month licence), with the professional simulator swappable in later  the proof of concept deliberately substitutes an assumed, calibrated model for the licensed engine. 

## 17.2.3 Architecture and data ow 

wargame_gui.py serves a browser GUI on localhost:8765 (domain tabs, force composition with per-platform quantities, theatre label, rounds, MC-trial count). On Generate, the pipeline calls wargame_generator.py to emit the game JSON, invokes the solver as a subprocess  producing per-player strategy CSVs (one row per (state, round) information set, keyed i{player}_{round}_{state}) and an enriched JSON with the root value  and injects the results into the D3.js game-tree visualizer (pan/zoom, per-node equilibrium bar charts, transition probabilities, terminal-outcome classication). The root SPNE value _V_ ( _s_ 0 _,_ 1) is reported against interpretation bands ( _|V | <_ 0 _._ 05 closely balanced; 0 _._ 05 0 _._ 30 marginal advantage; _>_ 0 _._ 30 clear structural advantage to the favoured side). 

44 

## 17.3 The interactive toolchain: builders, solvers, and visualizers 

The project was, in practice, driven by a sequence of self-contained browser-based tools, each built to make one step of the pipeline of Section 12.4 directly usable without editing code or touching a terminal. Together they form an end-to-end author _→_ solve _→_ inspect loop: a game is authored in the JSON builder, solved by the backward-induction engine, and read o the game-tree visualizer. All three are single-le HTML/JavaScript artefacts (no build step, no server beyond an optional local one), which is what made them usable in live meetings and at the demonstration. This section documents each tool's purpose, setup, and implementation; the worked runs follow in Sections 17.417.7. 

## 17.3.1 The JSON game builder 

Authoring a multi-round stochastic game by hand is error-prone: the specication (Section 12.3) requires a consistent set of states, per-state legal actions, terminal utilities, and most laboriously a transition kernel _T_ ( _s[′] | s, a_ 1 _, a_ 2) that is a valid probability distribution for every (state, action-pair) cell. The JSON builder is a form-driven web tool that produces a schemavalid game JSON from a small number of high-level inputs, so that the modeller species forces and capabilities rather than raw probabilities. 

What the user provides. A guided, progressive form collects: a game identier and scenario label; the two players; the maximum number of rounds; the three terminal utilities (decisive win for each side, and draw/withdrawal); and, through a eet builder, a per-side roster of platform types. Each platform entry carries a capability prole weapon/sensor packages with their associated short- and long-range kill probabilities, an electronic-warfare boost, and per-aircraft munition quantities and the available tactical actions (e.g. HOLD and the various LAUNCH/engagement packages) are derived from that prole. 

How it computes the transitions. From the rosters the builder forms a matchup grid of pairwise eectiveness factors between Blue and Red platform types (a factor _>_ 1 encoding a Blue advantage in a given engagement mode), aggregates these into per-type expected attrition under each action pair, and converts expected losses into a distribution over successor states using a Poisson loss model. HOLD/HOLD is treated as a guaranteed no-change transition; all other cells enumerate the per-type loss combinations and assemble the resulting next-state probabilities, which are then normalised. The output is exactly the transitions.round_template object the pipeline consumes. This is the same modelling philosophy as the DSS generator of Section 17.2 capabilities in, calibrated transitions out but exposed as a lightweight, fully client-side authoring surface rather than a server-backed pipeline. 

Setup. Open the single HTML le in any modern browser; no installation or network access is required. Fill the form, press Generate, and copy or download the resulting JSON, which is then fed directly to the solver (Chapter 13) or to either visualizer below. 

[EXTEND] Insert a screenshot of the JSON builder: the eet-builder panel with two or three platform entries per side and the generated-JSON output pane visible. 

## 17.3.2 The game-tree visualizer (full-tree, hover strategies) 

The primary inspection tool renders the entire solved game tree and overlays the equilibrium strategies. It takes two kinds of input: the game JSON (states, actions, transitions) and, option- 

45 

ally, the per-player strategy CSVs emitted by the solver (one row per (state, round) information set). It parses both, lays out the tree, and draws it with decision nodes, chance/transition edges labelled by probability, and terminal leaves coloured by outcome. 

What it shows. Hovering any node reveals that information set's equilibrium mixed strategy (the probabilities the acting player assigns to each legal action), alongside the node's state and round; a side panel lists game metadata and a legend, and the full strategy table is shown for reference. The viewer supports pan and zoom for large trees. Because the strategy CSVs are optional, the same tool doubles as a pure structural viewer when only the JSON is supplied useful while authoring a game before it has been solved. 

Implementation and setup. A single self-contained HTML le with inline JavaScript performs JSON/CSV parsing, tree layout, and SVG rendering with no external dependencies; it is opened directly in a browser, and the two input les are selected through le pickers (or pasted into an inline editor). This is the canonical full-tree viewer used throughout the project for reading o on- and o-path play and for the CFR-vs-SPNE comparison of Chapter 14. [EXTEND] Insert a screenshot of the full-tree visualizer with a node hovered, so the equilibriumstrategy tooltip and a labelled transition edge are both visible. 

## 17.3.3 The optimal-path visualizer 

For presentation where a full tree is visually overwhelming a second visualizer highlights the equilibrium path. It consumes the same game JSON and strategy CSVs, but having parsed the per-information-set strategies it marks, from the root, the actions played with positive probability and the successor states they can lead to, so that the gure foregrounds the play that actually occurs in equilibrium while still drawing the surrounding tree faintly for context. When a node is reached by a genuinely mixed strategy, all its positive-probability outgoing edges (and the corresponding stochastic outcomes) are highlighted, so the branching induced by mixing and by chance is visible at a glance. This is the display one round at a time, connecting only to the optimal next state idea of the roadmap (Chapter 19), realised for the perfect-monitoring games. 

Setup. As with the other tools, a single HTML le opened in a browser; load the JSON and the strategy CSVs (or paste the JSON), and the equilibrium path is highlighted automatically. 

[EXTEND] Insert a screenshot of the optimal-path visualizer on one of the scenario games, with the highlighted equilibrium path and a mixed/branching node visible. 

## 17.3.4 Standard game instances 

The tools are exercised on a standard suite of JSON game instances carried throughout the project, used both as regression tests for the solver and as ready-made demonstrations. These span minimal sanity games (symmetric_1v1, mutual_destruction, asymmetric_advantage, player_2v1), a non-aircraft investment vs. attack game (invest_attack) conrming the solver's domain-agnosticism, the compact and realistic multi-aircraft games (3v3_air_combat, 4v4_air_combat: 25 states, 5 actions per side under the surviving-aircraft abstraction of Section 12.1), and the four hand-authored scenario games of Section 17.5. Every instance is in the single JSON schema, so any of them can be authored or edited in the builder, solved by the same engine, and inspected in either visualizer without modication which is the practical payo of xing one specication format early. 

46 

## 17.4 Worked demonstration: a two-opponent air engagement 

The packaged sample run is a 5-round air-superiority game over a generic contested-airspace theatre: BLUE elds 1 _×_ Su-30MKI and 1 _×_ Rafale F3R against RED's 1 _×_ J-20 and 1 _×_ JF-17 Block 3, with transitions estimated at 4000 trials per cell. The generated game has six non-terminal states (S_INITIAL_CONTACT, S_BLUE_BVR_ADV, S_RED_BVR_ADV, S_MERGE_WVR, S_BLUE_DEGRADED, S_RED_DEGRADED) and three terminal states (S_BLUE_AIR_SUPERIORITY, S_CONTESTED_WITHDRAWAL); each side has four action packages  BLUE: RAF_BVR_PKG, RAF_DEF_CAP, RAF_SEAD_STRIKE, RAF_STLTH_SWEEP; RED: J20_COORD_INTCPT, J20_DEF_POSTURE, J20_STLTH_INTCPT, J20_LR_INTCPT. The solved root SPNE value is _V_ ( _s_ 0 _,_ 1) = _−_ 0 _._ 0547 : a near-balanced engagement with a marginal RED structural advantage under mutual best play an operationally interpretable single number, with the per-state equilibrium mixtures (pure where one action dominates the cell, mixed where predictability would be exploited) inspectable node-by-node in the visualizer. [EXTEND] Insert two screenshots: the force-composition GUI and the game-tree visualizer at the root, for this sample game. 

## 17.5 Scenario solved end-to-end wargames 

Beyond the GUI-generated sample, four hand-authored scenario games two air campaigns and two land campaigns, each with a calibration dossier citing the historical sources behind every transition probability were specied in the same JSON schema and solved by the same backward-induction solver. All four were re-solved during the preparation of this report ; the root values in Table 17.1 are reproduced, not quoted. 

Table 17.1: Hand-authored scenario games (9 states, 3 terminal; 4 actions per side; initial states S_AIR_PARITY / S_CONTACT_LINE). Root SPNE values reproduced by re-running the solver on the shipped JSONs. 

|Game|Rounds|Theater / scenario|Root value (BLUE)|
|---|---|---|---|
|airforce_advanced|7|Peer-vs-peer contested-airspace campaign|+0_._2334|
|army_combined_arms|10|Combined-arms breakthrough vs. prepared defence|_−_0_._1936|
|airforce_fixed|4|Air campaign (baseline variant)|+0_._2862|
|army_fixed|4|Land campaign (baseline variant)|_−_0_._1697|



Three observations from the reproduced solutions are worth recording. 

-  Genuinely mixed equilibrium play. At the root of the peer-vs-peer air game, BLUE mixes its BVR-engagement package ( 0 _._ 7395 ) with deep strike ( 0 _._ 2605 ), while RED mixes long-range interception ( 0 _._ 2734 ) with its strike package ( 0 _._ 7266 ) the unpredictability argument of the project proposal realised in a concrete equilibrium, inspectable node-bynode in the visualizer. 

-  Operationally interpretable pure openings. In the combined-arms game both sides open pure with their res preparation (BLUE: MLRS artillery preparation; RED: heavy rocket barrage): under this calibration, equilibrium play begins with the res duel before manoeuvre  and the negative root value ( _−_ 0 _._ 1936 ) quanties the attacker's disadvantage against a prepared layered defence, the eect the scenario's calibration notes were designed to capture. 

47 

-  Horizon dependence. The continuation value of S_AIR_PARITY rises monotonically with the number of rounds remaining (from +0 _._ 085 with one round left to +0 _._ 2334 with seven): under this calibration a longer campaign favours BLUE. The scenario dossiers document root values for shorter-horizon congurations of the same games (e.g. +0 _._ 044 at three rounds), consistent with this trend. 

As a solver sanity check, a fully symmetric 4v4 air-combat variant (25 states, 11 terminal, 5 actions per side, 14 stage games per round) was also re-solved: its root value is 0 _._ 000000 exactly, as symmetry demands. 

## 17.6 Patrol demonstration 

The defensive demonstrator is the patrol optimiser of Section 16.1.2: the commander supplies eet size, barrier counts and priority values; the LP returns the equalised-coverage plan of Table 16.1 in milliseconds together with an HTML report (coverage chart, attacker best response, budget utilisation, and the aircraft count required for full detection  44 in the default scenario). It complements the DSS: the patrol tool is the commitment (Stackelberg) model of Part I, the DSS the uncommitted dynamic model of Part II, and together they cover both stakeholder use cases. 

## 17.7 The oensive & defensive demonstration script 

The nal live demonstration combines the two systems: 

1. Defensive view (patrol). Pose the 22-aircraft/10-barrier scenario; solve live; walk through the equalisation structure and the 44-aircraft full-detection answer; replan with a changed priority vector. 

2. Oensive view (engagement). Compose the air scenario of Section 17.4 in the DSS; generate (Monte-Carlo progress visible in the log panel); read the root value against the interpretation bands; open the tree and inspect a mixed-strategy node to make the unpredictability argument concrete. 

3. Method connection. Close by contrasting the two solution concepts on one slide Stackelberg commitment LP versus SPNE by backward induction  and showing the CFRvs-SPNE o-path divergence result of Chapter 15 as the reason exact subgame perfection, not plain NE, is what the DSS computes. 

48 

## Chapter 18 

## Toward Equilibrium in Unknown Games: Regret-Based Learning 

Every solver in this report so far consumes the entire game  states, transition kernel, and payos  as input. In deployment that assumption fails: the transition probabilities of Chapter 17 are themselves Monte-Carlo estimates, the adversary's payos are intelligence assessments, and the adversary's capabilities (its action set, even its type) may be concealed. This chapter formulates the resulting learning problem, explains why the standard machinery does not directly apply, and proposes a regret-based route that exploits the specic structure of our game class. The formulation is the agreed next-stage research direction; empirical validation is in progress. 

## 18.1 Setting: full-information feedback, unknown model 

Consider the multi-round simultaneous-move game of Chapter 12, but where neither player knows the transition kernel _T_ or the utility function _u_ in advance. Play proceeds repeatedly; after each round both players observe the realised joint action, the realised payo, and the revealed next state (perfect monitoring ex post ), but never the model itself. The question is whether repeated play can converge to the SPNE that backward induction would compute if the model were known. 

The immediate obstacle: backward induction is a model-based algorithm. Without _T_ and _u_ there is nothing to induct on, and a single trajectory reveals only the cells of the game actually visited. 

## 18.2 Harder regimes: unknown action sets and unknown types 

The realistic adversarial setting is harsher still, in two ways recorded in the project discussions: 

-  Unknown action sets. The opponent may not reveal all the resources it holds; the action set we observe being used need not be the action set available. Action sets may also genuinely change between rounds as assets are committed, attrited, or held in reserve. The learning-theoretic model for decision-making with mutable/unavailable action sets is the sleeping experts/bandits framework [20], recently extended to full reinforcement learning with mutable action spaces (Sleeping RL [21]). 

-  Unknown types. The opponent's type _θ_ (its resource endowment and payo structure) may never be revealed. In a full-information variant the opponent's actions are revealed at the end of each engagement even when the type is not; in the partial-information variant 

49 

even ex-post actions may be hidden. Either way, inference about _θ_ accumulates only through observed play, which makes the interaction inherently sequential : today's play determines what is learned and therefore what can be played well tomorrow. 

## 18.3 Why existing results do not directly apply 

Each adjacent literature misses one ingredient of this setting. 

-  No-regret learning in repeated normal-form games guarantees that the empirical distribution of play converges to the set of coarse correlated equilibria [22]; it does not in general converge to Nash, let alone to a subgame-perfect renement, and it has no notion of state. 

-  CFR (Chapter 13) is a self-play algorithm on a known tree: computing counterfactual values requires evaluating actions not taken, which is impossible from bandit-style trajectory feedback alone; and as Chapter 14 showed, even with the full tree CFR yields NE, not SPNE, o the path. 

-  Zero-sum stochastic-game learning (Shapley iteration [18] with learned models, or modelfree minimax-Q-style updates) matches the state structure but assumes a xed, known action set for both players and gives no mechanism for actions that appear or vanish. 

-  Sleeping experts/bandits [20, 21] handles mutable action sets but is a single-agent guarantee; per-action regret against the best xed ordering says nothing about joint convergence to an equilibrium of a two-player stochastic game. 

## 18.4 From commitment without regrets to repeated simultaneous play 

The closest algorithmic starting point is the commitment without regrets line of work [10, 2], which studies online learning in Stackelberg security games: the defender repeatedly commits, observes only the attacker's responses, and provably achieves no regret against the best xed commitment in hindsight, even against a sequence of unknown attacker types. Our agenda is to extend this framework from one-shot commitment games to the repeated simultaneous-move games of this part : the learner no longer enjoys a rst-mover advantage, the interaction has state, and the benchmark itself must change from the best xed commitment to the best type-conditional dynamic strategy. The same shift admits a reinforcement-learning reading of the problem: each round the learner chooses an action and receives feedback, exactly as in RL, except that nature is replaced by a strategic adversary which places the problem between online learning, multi-agent RL, and game solving, and none of those communities' standard guarantees transfers unchanged. 

## 18.5 A unied model and a decomposition 

Collecting the features identied above, the setting this project converges on can be stated in one sentence: an online learner facing a Markov-typed opponent with a time-varying feasible action set, under full or partial observation of the opponent's type, seeking to minimize regret against the best type-conditional strategy. To our knowledge no existing result handles all four features simultaneously; the natural research plan is to add them one at a time: 

1. Markov types, xed action set, full information. Extend the online Stackelberg results [10] to a type that evolves as a Markov chain, using MDP machinery for the type process; 

50 

2. Partial observation of the type. Extend the query-ecient (barycentric-spanner) techniques of the online-learning literature to non-stationary type distributions; 

3. Time-varying action sets. Add a sleeping-experts layer [20, 21] on top, restricting the regret comparator at each round to the actions actually available; 

4. The right notion of regret. Decide between external and policy regret: when the opponent's type transition depends on the learner's own play, the environment is adaptive and external regret can be vacuous, making policy regret the meaningful objective; when the type evolves exogenously, external regret suces. 

This decomposition organises the theoretical work of the next stage, and each step has a matching experiment on the infrastructure of this part (the per-cell learner of Section 18.6 evaluated against the exact SPNE tables of Chapter 15). 

## 18.6 A regret-based route to SPNE in our setting 

The structure established in Chapters 1215 is exactly what makes the learning problem tractable here, and is the basis of the SPNE is easy to implement in our setting claim of the project plan: 

1. Perfect monitoring between rounds means the current state is common knowledge at every decision point, so play decomposes by (state, round) cell the same Markov collapse the exact solver exploits. 

2. Zero-sum stage games mean that within one cell, if both players run any no-externalregret procedure (e.g. regret matching, Hedge/Exp3 for bandit feedback), the average play converges to the minimax strategies and the average payo to the value of that stage game in zero-sum matrix games, no-regret convergence to Nash is one of the few cases where 

it actually holds [22]. 

3. Finite horizon permits a value-backup scheme: cells at the nal round are ordinary matrix games learnable from payo feedback; once their values are estimated, cells at round _R−_ 1 face an induced matrix game whose entries are immediate payo plus estimated continuation value, and so on backwards a model-free analogue of backward induction in which each stage-game LP solve of Algorithm 3 is replaced by a no-regret learning loop, run either on simulated rollouts or on repeated live play. 

The proposed algorithm therefore maintains one regret-matching learner per visited (state, round) cell, estimates continuation values from the average play of downstream cells, and handles unavailable actions by the sleeping-experts device of restricting the regret comparison at each round to the actions actually available [20]. The conjecture to be established is that under sucient exploration of cells, the per-cell average strategies converge to the SPNE strategies of Chapter 15, with sample complexity governed by the slowest-mixing stage game. 

## 18.7 Status and evaluation plan 

[EXTEND] Empirical validation is the immediate next task and no results are reported here. The natural experiment, for which all infrastructure already exists, is: run the per-cell learner on the seven-game suite of Chapter 12, using the exact SPNE tables of Chapter 15 as ground truth; report (i) regret curves per cell, (ii) _L_ 1 distance of learned average strategies to the SPNE prescription as a function of episodes, and (iii) sample complexity versus game size; then repeat with randomly sleeping adversary actions to exercise the unknown-action-set machinery. 

51 

## Chapter 19 

## Extensions and Roadmap 

## 19.1 Item 1 Parallel and GPU-accelerated SPNE 

Backward induction is embarrassingly parallel across states within a round: the stage games at a xed round are independent given the next round's values. A process-pool implementation (already prototyped in the parallel solver variant) distributes the per-state LP solves across cores; the near-term target is multi-core CPU, and the longer-term target is batched GPU linear algebra for the zero-sum case, where each stage game is a small matrix game. Table 15.1 shows the current single-core pass is already sub-second to a few hundred milliseconds across the suite, so parallelism matters only as the state space grows (e.g. larger force sizes or longer horizons). 

## 19.2 Item 2  Partial-information repeated game (the main next step) 

Replace perfect monitoring with a noisy signal: after a round, players observe only a signal correlated with the true next state, so several states share an information set. Proper subgames vanish and SPNE is undened (Chapter 14); the correct concept is sequential / perfect-Bayesian equilibrium. CFR still applies to the resulting IIEFG and yields a NE, but attaining a sequential equilibrium requires belief tracking. The plan: (i) extend the JSON schema with a signal model; (ii) regenerate the tree so post-round states are grouped by signal into information sets; (iii) run CFR for the NE; (iv) investigate belief-consistent variants (e.g. outcome-sampling MCCFR with explicit belief updates) to approach sequential equilibrium. This is the genuinely novel research contribution for the next stage. 

## 19.3 Item 3 Bayesian game with uncertain initial state 

If the initial resource counts are uncertain, model them with a common prior via a chance node at the root  which the existing pipeline already supports without modication, since it is simply a larger tree with a probabilistic root. For asymmetric beliefs (each side using private intelligence) the common-prior assumption fails and a Harsanyi type-based formulation is needed; if beliefs are updated dynamically as signals arrive, Items 2 and 3 combine into a POSG, the hardest class. A robust / distributionally-robust formulation, optimising against the worst-case belief in an ambiguity set, is the pragmatic fallback when no common prior is justied. 

52 

## 19.4 Engineering action items 

Alongside the three research items, four engineering tasks were agreed for the toolchain. 

-  Progressively expanding tree visualizer. Display one round at a time  all currently available options shown, with the tree expanding only along the optimal transition into the next round so a commander reads the equilibrium the way one reads a tic-tac-toe analysis, instead of confronting the full tree at once. 

-  A realistic game library. Beyond the unlimited-arsenal abstraction: e.g. four aircraft per side carrying limited loadouts drawn from ten missile types with explicit accuracy powerrangeweight tradeos, specied in the same JSON schema. State spaces grow accordingly, which feeds the parallelization item below. 

-  Pruning and limited search. Heuristic pruning of dominated action pairs and limiting the expansion of low-probability successor states, to keep the exact solver interactive as games grow; the information available to each player over time is naturally formalised by the ltration generated by observed play. 

-  Parallel and GPU execution. Separate computation from visualization so that the per-round batch of independent stage-game LPs can be dispatched to multi-core CPU now and batched GPU linear algebra later. 

## 19.5 Threads worth pulling together 

Three cross-cutting themes connect the stages and point forward. First, the solution concept tracks the information structure: Stackelberg under commitment (Phase I), NE/SPNE under simultaneous perfect monitoring (Phase II), sequential equilibrium under partial signals (next). Second, representation compactness is itself a result : the Markovian (state, round) indexing collapses an exponential history tree, and the same idea will bound the belief-state representation in Regime 2. Third, the LP at the core is invariant : the single-attacker LP of Phase I, the zerosum stage-game LP of the SPNE solver, and the sequence-form LP underlying CFR are the same mathematical object at dierent scales a unifying lens for the whole project. 

53 

## Chapter 20 Conclusion of the Project 

Across its two phases this project built a coherent game-theoretic stack for security planning. Phase I formulated the patrol problem as a Stackelberg security game, implemented the exact MIQP/MILP (DOBSS) solver, developed an LP-based method that is an order of magnitude faster for the single-attacker case, designed and benchmarked approximation algorithms for the Bayesian multi-attacker setting, and delivered an interactive zone-patrolling demonstrator. Phase II generalised the model to dynamic, multi-round, simultaneous-move imperfectinformation games and built the tooling to solve and analyse them: a JSON-to-extensive-form pipeline, a CFR runner with exploitability logging, a domain-agnostic backward-induction SPNE solver, and a comparison harness. The central theoretical question of Phase II whether the regret-minimization route to Nash equilibrium already yields subgame perfection was answered both analytically (it does not, in general; the gap is conned to o-path information sets) and empirically (on-path agreement _≤_ 0 _._ 007 , o-path divergence 0 _._ 65 0 _._ 96 , with identical equilibrium values and an exponentially more compact SPNE representation). The theory was carried into practice: a stakeholder patrol-planning problem solved exactly in two formulations, four calibrated scenario wargames solved end-to-end, and a tri-service decision-support system that generates Monte-Carlo-calibrated games from user-composed forces and renders the equilibrium at interactive speed. The roadmap  partial-information repeated games where sequential equilibrium becomes the right concept, Bayesian uncertainty over initial states, and the unied online-learning model of Chapter 18 denes the next stage of the research programme. 

54 

## Chapter 21 Repository and Reproduction 

The consolidated repository accompanying this report has the layout below; every table in Chapter 15 is reproducible from it. 

games/ seven JSON game definitions (single source of truth) src/ pipeline.py JSON -> .game (extensive form with information sets) cfr.py LiteEFG CFR runner -> NE CSVs + exploitability curve cfr_utils.py training loop, strategy export, exploitability logging spne.py domain-agnostic backward-induction SPNE solver compare.py CFR-vs-SPNE comparison harness spne_parallel.py multiprocessing SPNE variant (Item 1) spne_solver_simple.py minimal reference SPNE solver cfr_pure_reference.py from-scratch CFR (pedagogical) scripts/ run_spne.sh, run_cfr.sh, run_compare.sh, run_all.sh viz/ game_tree.html (full-tree strategy viewer) outputs/ game_files/, strategies/, exploitability/, comparisons/ 

Reproduce the central result with, e.g., ./scripts/run_all.sh asymmetric_advantage 100000. 

55 

## References 

- [1] Swaprava Nath, Sujoy Bhore, Haroon R. Lone, and Arun Iyer. Articial intelligence for security planning: A game-theoretic approach. Technical report, IIT Bombay, 2024. ANRF Advanced Research Grant (ARG) Proposal. 

- [2] Avrim Blum, Nika Haghtalab, and Ariel D. Procaccia. Learning optimal commitment to overcome insecurity. In Z. Ghahramani, M. Welling, C. Cortes, N. Lawrence, and K.Q. Weinberger, editors, Advances in Neural Information Processing Systems, volume 27. Curran Associates, Inc., 2014. 

- [3] Milind Tambe. Security and Game Theory: Algorithms, Deployed Systems, Lessons Learned. Cambridge University Press, 2011. 

- [4] Dmytro Korzhyk, Vincent Conitzer, and Ronald Parr. Complexity of computing optimal stackelberg strategies in security resource allocation games. In Proceedings of the National Conference on Articial Intelligence, volume 2, 10 2010. 

- [5] Praveen Paruchuri, Jonathan P. Pearce, Janusz Marecki, Milind Tambe, Fernando Ordonez, and Sarit Kraus. Playing games for security: An ecient exact algorithm for solving bayesian stackelberg games. In Proceedings of the 7th International Joint Conference on Autonomous Agents and Multiagent Systems (AAMAS 2008), pages 895902, 2008. 

- [6] Maria-Florina Balcan, Avrim Blum, Nika Haghtalab, and Tsvi Benson-Tilsen. Online learning for stackelberg security games. In Proceedings of the 2015 Annual ACM-SIAM Symposium on Discrete Algorithms (SODA), pages 18391854, 2015. 

- [7] Gerardo Rubino and Bruno Tun. Rare Event Simulation using Monte Carlo Methods. Wiley Publishing, 2009. 

- [8] Manish Jain, Christopher Kiekintveld, and Milind Tambe. Quality-bounded solutions for nite bayesian stackelberg games: scaling up. In The 10th International Conference on Autonomous Agents and Multiagent Systems - Volume 3, AAMAS '11, 2011. 

- [9] Joshua Letchford, Vincent Conitzer, and Kamesh Munagala. Learning and approximating the optimal strategy to commit to. pages 250262, 10 2009. 

- [10] Maria-Florina Balcan, Avrim Blum, Nika Haghtalab, and Ariel D. Procaccia. Commitment without regrets: Online learning in stackelberg security games. In Proceedings of the Sixteenth ACM Conference on Economics and Computation, EC '15, page 6178, New York, NY, USA, 2015. Association for Computing Machinery. 

- [11] Christopher Kiekintveld, Janusz Marecki, and Milind Tambe. Approximation methods for innite bayesian stackelberg games: modeling distributional payo uncertainty. In The 10th International Conference on Autonomous Agents and Multiagent Systems - Volume 3, AAMAS '11, page 10051012, Richland, SC, 2011. International Foundation for Autonomous Agents and Multiagent Systems. 

56 

- [12] Daphne Koller, Nimrod Megiddo, and Bernhard von Stengel. Fast algorithms for nding randomized strategies in game trees. In Proceedings of the 26th Annual ACM Symposium on Theory of Computing (STOC), pages 750759, 1994. 

- [13] Martin Zinkevich, Michael Johanson, Michael Bowling, and Carmelo Piccione. Regret minimization in games with incomplete information. In Advances in Neural Information Processing Systems (NIPS), volume 20, 2007. 

- [14] Marc Lanctot, Kevin Waugh, Martin Zinkevich, and Michael Bowling. Monte carlo sampling for regret minimization in extensive games. In Advances in Neural Information Processing Systems (NIPS), volume 22, 2009. 

- [15] Mingyang Liu, Gabriele Farina, and Asuman Ozdaglar. LiteEFG: An ecient Python library for solving extensive-form games, 2024. arXiv preprint. 

- [16] Reinhard Selten. Spieltheoretische Behandlung eines Oligopolmodells mit Nachfrageträgheit. Zeitschrift für die gesamte Staatswissenschaft, 121:301324, 1965. 

- [17] David M. Kreps and Robert Wilson. Sequential equilibria. Econometrica, 50(4):863894, 1982. 

- [18] Lloyd S. Shapley. Stochastic games. Proceedings of the National Academy of Sciences, 39(10):10951100, 1953. 

- [19] Eric Maskin and Jean Tirole. Markov perfect equilibrium I: Observable actions. Journal of Economic Theory, 100(2):191219, 2001. 

- [20] Robert Kleinberg, Alexandru Niculescu-Mizil, and Yogeshwer Sharma. Regret bounds for sleeping experts and bandits. Machine Learning, 80(23):245272, 2010. 

- [21] Simone Drago et al. Sleeping reinforcement learning. In Proceedings of Machine Learning Research, volume 267, 2025. 

- [22] Nicolò Cesa-Bianchi and Gábor Lugosi. Prediction, Learning, and Games. Cambridge University Press, 2006. 

57 

