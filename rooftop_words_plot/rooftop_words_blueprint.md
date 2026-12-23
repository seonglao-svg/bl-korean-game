# 옥탑방의 말 (*Rooftop Words*) — Story, Gameplay & Yonsei/TOPIK 1–6 Blueprint (v2.2)

A **BL modern urban-fantasy Korean learning game** for learners who already read Hangul, progressing from **TOPIK 1 → TOPIK 6** and aligned with **Yonsei University Korean Books 1–6 (*연세 한국어 1–6*)**.

---

## 1. Story Premise: *The Sealed Past*

### Opening (Act 1–2 · Daily Comedy)
You wake up on an unfamiliar Seoul rooftop (**옥탑방**) with missing memories and discover everyone around you speaks **only Korean**, with barely a few broken words of your native language (selectable UI/helper language: **EN / 繁體中文 / 简体中文**).

At first, life unfolds as a chaotic slice-of-life rom-com: burnt ramyeon, downstairs coffee shifts, neighborhood errands, and accidentally slipping into casual speech with the intimidating building owner.

### The Hidden Truth & Level 3 Magical Pivot
You did not land on this rooftop by chance. **Before the game begins**, you broke a forbidden contract in Seoul's hidden supernatural stratum to save someone—and the price of survival sealed away both your **memories** and your **Korean fluency**.

* **Acts 1–2 (TOPIK 1–2):** The magic stays hidden in plain sight because you literally cannot parse the subtext yet. Brief muffled **Memory Flashbacks** (*기억의 조각*) surface as fleeting déjà vu without spoiling the twist.
* **Act 3+ (TOPIK 3–6):** Once your Korean unlocks intermediate connectors, emotional quotations (`-다니요?`, `-단 말이에요?`), and reminiscence grammar (`-더라`, `-곤 하다`), you overhear what they have been hiding: the rooftop is a **Threshold House (경계의 옥탑방)**, your spoken Korean channels **언령 (*Eonryeong* — Word-Soul)**, and **all four men share a hidden past with you**.

---

## 2. Cast, Speech Registers & Hidden Back-Histories

All 4 love interests appear throughout the **Shared Main Story**, guaranteeing continuous practice across every Korean register from Act 1 through Act 6.

| Character | Register | Comedy Hook (Act 1–2) | Hidden Past with You *(Memory Flashbacks)* |
| :--- | :--- | :--- | :--- |
| **하민준** *(Ha Minjun)* | **반말** *(Casual)* | Loud, chaotic same-age roommate who laughs at your word order then cooks for you | **Former Partner-in-Crime:** You rescued him when he fled the Ward Guild. He acts carefree so you won't feel crushed by guilt—terrified you'll leave once you remember. |
| **서도윤** *(Seo Doyun)* | **해요체** *(Polite everyday)* | Warm downstairs café hyung who effortlessly decodes your broken Korean | **The Silent Witness:** He helped draft the emergency seal that saved your life—and secretly pays the magical toll keeping the rooftop invisible. |
| **강태현** *(Kang Taehyun)* | **하십시오체 & 높임말** *(Formal / Honorific)* | Immaculate building owner scandalized whenever you accidentally slip into 반말 | **Former Rival / Contract Officer:** Sent by the Contract Bureau to arrest you before the wipe—yet quietly burned your file and hid you on the rooftop instead. |
| **백연우** *(Baek Yeonwoo)* | **문어체 / 해라체** *(Literary / Written)* | Deadpan attic antiquarian who treats cup noodles as tragedy and hides glowing talismans | **The One Who Pulled You Back:** Century-bound scholar who staked his own time to tether your fading soul across the threshold when the contract shattered. |

### Memory Flashback System (*기억의 조각*)
* **Act 1–2 (Muffled Déjà Vu):** Triggered organically by an everyday object (a cracked mug, rain on glass, a cufflink)—half-intelligible whispered lines that linger without breaking the daily comedy tone.
* **Act 3–6 (Unmuffled Full Flashbacks):** Once your Korean reaches the required level and you bond with that LI, the memory replays in crystal-clear Korean, revealing who he truly was to you.

---

## 3. Player View vs. Game Master (Debug) View

> [!IMPORTANT]
> **Immersion-First Rule:** In the actual **Playable Player Version**, **all numbers, Affinity gauges, slot counters, Act/Yonsei labels, and Mistake Queue metadata are completely hidden**.

| Mode | What Appears on Screen | Purpose |
| :--- | :--- | :--- |
| **Player Mode *(Default)*** | Full-bleed **cinematic video stage** + natural **back-and-forth dialogue** (tap underlined Hangul words for quiet gloss/audio) + **diegetic story choices** when a pivotal test or evening choice triggers. Zero numbers, zero chapter badges, zero gamified HUD clutter. | Feels like playing an interactive Korean drama / cinema romance rather than a quiz app. |
| **Game Master Mode *(Debug Toggle)*** | Live Affinity numbers (`0–100`) & remaining Free-Time slots, current Act / Yonsei Book / TOPIK target, Video Cue Asset ID (`ep1_beat1_taehyun.mp4`), live Mistake Queue (`오답 노트`), Memory Flashback unlock state, Yonsei Cultural Notes, and the 11-Ending Gallery + New Game+ reset. | Authoring, playtesting, verifying the 2-LI cap, and mapping cutscenes to MiniMax H3 video files. |

---

## 4. Dialogue-First Learning & Scarcity-Driven Affinity Economy

### Scene Flow: *Dialogue → Pivotal Story Test → Branching Reaction*
Every learning beat plays out as a **multi-turn conversation between characters** (modeling the target Korean naturally in dialogue) **before** asking for player input. The test only appears at a **specific turning point in the conversation**, where the player's Korean response directly shapes the character's reaction and story flow.

```mermaid
flowchart LR
    A["Multi-Turn Learning Dialogue (Video Cutscene + Back-and-Forth)"] --> B["Pivotal Story Moment (Player Korean Choice)"]
    B -->|Natural Korean| C["Warm / Impressive Story Reaction (+Full Hidden Affinity)"]
    B -->|Mistake| D["Comedy Misunderstanding Reaction (+Partial Affinity + Hidden Mistake Queue)"]
    D --> E["Recycled Naturally in a Future NEW Scene (Recovers Remaining Affinity)"]
    C --> F["Diegetic Evening / Free-Time Choice (Pick 1 LI)"]
    E --> F
    F --> G{"Hidden Affinity >= 100 by Finale?"}
    G -->|"1 LI >= 100"| H1["4 Single-LI Endings"]
    G -->|"2 LIs >= 100 (Climax Standoff!)"| H2["Choose 1 (Single) OR Stay Indecisive (6 Double-LI Endings!)"]
    G -->|"0 LIs >= 100 (Spread Evenly)"| I["1 No-LI Rooftop Found-Family Ending"]
```

### Hidden Affinity Economy *(Strict Max-2 LI Cap → 11 Unlockable Endings)*
Tracked invisibly under the hood (visible in Game Master mode):

| Source | Points | Rule / Anti-Exploit Safeguard |
| :--- | :--- | :--- |
| **Shared Main Story** *(Acts 1–6)* | `+20` per LI (`80` total) | All 4 LIs appear continuously so players practice all 4 speech levels |
| **Choosable Free-Time Slots** *(16 slots in full game; 4 scaled slots in test-play)* | `+10` per slot (`160` distributable) | Player chooses **1 of the 4 LIs** via natural story prompts |
| **Mistake-Recycling Redemption** | Recovers missed slot points (`+3` on mistake + `+7` on redemption = `+10` max) | Never traps the player on one scene *and* prevents farming mistakes to break the 2-LI cap |
| **Ending Threshold** | **`100` Affinity** *(requires `20` base + `8` Free-Time slots)* | Unlocks Act 6 Ending Eligibility |

#### The 11 Unlockable Endings (`4 Single + 6 Double + 1 No-LI`)
* **4 Single-LI Romance Endings** *(1 LI ≥ 100, or choosing decisively during a 2-LI standoff)*:
  1. **하민준** — *Sunlight on the Rooftop*
  2. **서도윤** — *Midnight Coffee & Forgiven Debts*
  3. **강태현** — *Clause Voided (Beyond Formality)*
  4. **백연우** — *A Century Rewritten*
* **6 Double-LI "Indecisive / Both Together" Endings** *(Exactly 2 LIs simultaneously hit `100`, triggering a high-tension Act 6 standoff where refusing to let either go unlocks a unique pair route)*:
  5. **하민준 × 서도윤** — *Warmth & Brew*
  6. **하민준 × 강태현** — *Chaos vs. Order*
  7. **하민준 × 백연우** — *Threshold Guardians*
  8. **서도윤 × 강태현** — *Ledger & Bureau*
  9. **서도윤 × 백연우** — *Ink & Espresso*
  10. **강태현 × 백연우** — *Contract & Curse*
* **1 No-LI Ending** *(0 LIs ≥ 100 — e.g., spreading time evenly across all 4 at ~60 each)*:
  11. **Rooftop Found-Family (Solo / Friendship)** — Unlocks **New Game+** preserving TOPIK mastery.

---

## 5. Yonsei University Korean Books 1–6 (*연세 한국어 1–6*) + TOPIK 1–6 Checklist

| Act | Yonsei Book & TOPIK | Core Yonsei Topics & Grammar Checklist | How Rooftop Words Teaches It |
| :--- | :--- | :--- | :--- |
| **Act 1** | **Yonsei 1 (1-1 & 1-2)** · TOPIK 1 *(~800 words)* | Greetings & intro (`-입니다/입니까?`, `-아/어요`), house & locations (`에/에서`), food & ordering (`주세요`, `-(으)십시오`), numbers/time, shopping, transport, phone calls, weather | **Move-In Comedy:** Taehyun introduces `하십시오체` right in Act 1 (matching Yonsei 1-1!), Doyun anchors `해요체`, Minjun brings casual daily survival. |
| **Act 2** | **Yonsei 2 (2-1 & 2-2)** · TOPIK 2 *(~1,500–2,000 words)* | Duration (`-(으)ㄴ 지`), errands/subway/clinic (`-(으)려면`, `-아야/어야 되다`), invitations (`-(으)ㄹ래요?`, `-지요?`), **basic indirect quotation** (`-다고/라고/자고 하다`), basic honorifics | **Rom-Com Outings:** Relaying messages between roommates, neighborhood errands, and the first muffled Memory Flashback. |
| **Act 3** | **Yonsei 3 (3-1 & 3-2)** · TOPIK 3 | **Past reminiscence (`-더라`, `-곤 하다`, `-다가도`)**, apologies & refusals (`-고 해서`, `곤란할 것 같은데요`), **emotional quotes (`-는다면서요?`, `-다니요?`, `-단 말이에요?`)**, `-는데`, `-거든`, `-잖아요` | **Urban Fantasy Twist:** `-더라` / `-곤 하다` power unmuffled Memory Flashbacks; `-다니요?` drives confrontations when the rain freezes mid-air. |
| **Act 4** | **Yonsei 4 (4-1 & 4-2)** · TOPIK 4 | Social/media reading, persuasion, cause & nuance (`-는 바람에`, `-(으)ㄹ 뿐만 아니라`, `-는 척하다`, `-는 셈이다`), **idioms (`관용어`)**, Sino-Korean roots | **Secrets & Bureau Intrigue:** Contract Bureau dossiers, Seoul anomaly articles, persuasive **언령** dialogue clashes. |
| **Act 5** | **Yonsei 5 (5-1 & 5-2)** · TOPIK 5 | Written/plain style (`-ㄴ다/는다`), proverbs (`속담`), abstract themes, TOPIK II Q51–53 style formal completion (`-기 마련이다`, `-(으)ㄹ 뿐이다`) | **Crisis & Confessions:** Deciphering Yeonwoo's sealed ledger and crafting multi-clause Word-Soul declarations. |
| **Act 6** | **Yonsei 6 (6-1 & 6-2)** · TOPIK 6 | Four-character idioms (`사자성어`), literary/editorial discourse, full-register mastery | **Climax & 11 Endings:** Rewriting the Threshold contract and resolving every sealed memory. |
