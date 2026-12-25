# 《屋塔房的言語》（*옥탑방의 말 / Rooftop Words*）Gemini / Flow 真人韓劇電影感 Prompt 集（Live-Action K-Drama FMV）

> **視覺定調：** 真人韓劇互動影遊（Photorealistic Live-Action Korean Drama Cinema）——35mm 電影鏡頭質感、淺景深（`f/1.8`）、真實皮膚紋理與自然光影，專為 **Google Gemini（Imagen / Nano Banana）** 與 **Google Flow（Veo）** 9:16 直式電影短片最佳化。生成後可直接點選原型右上角 **「素材」** 即時套上舞台預覽！

---

## 一、全案統一電影攝影風格鎖定詞（Style Anchor）
生成所有角色與場景時，統一保留此攝影鎖定詞以維持同一部韓劇的色調、焦段與真實感：
- **攝影鎖定詞：** `Photorealistic live-action Korean drama film still, shot on ARRI Alexa Mini LF with 50mm anamorphic lens, f/1.8 shallow depth of field, natural skin texture, subtle 35mm film grain, cinematic Seoul colour grading, vertical 9:16 framing, no anime, no illustration, no CGI look, no text, no watermark.`

---

## 二、四位攻略角色真人定裝照 Prompt（9:16 直式電影近景／七分身）

> **一致性小貼士：** 在 Gemini 生成出最滿意的某位角色定裝照後，把該張圖當作 **參考圖（Reference Image）** 上傳到後續 Gemini 換裝／換場景對話或 Flow 的 First Frame，就能鎖住同一張韓國演員臉孔不跑臉！

### 1. 河敏俊（하민준 / Ha Minjun · 琥珀暖橘 `#d97706`）
- **氣質定位：** 22 歲陽光直爽韓系青年、帶點少年氣與溫暖笑眼（同齡室友）
- **Gemini 真人 Prompt：**
```text
Photorealistic live-action Korean drama film still, vertical 9:16 medium close-up portrait of a handsome 22-year-old Korean male actor in his early twenties, naturally messy chestnut-brown short hair, warm expressive dark-brown eyes, bright genuine boyish smile, natural skin texture. Wearing a cosy cream and caramel-amber two-tone cable-knit hoodie with sleeves slightly pushed up, a faint subtle old burn scar barely visible on the inside of his left wrist, casually holding a small worn silver metal keychain tag. Standing on a Seoul rooftop terrace at golden-hour sunset with soft blurred Namsan Seoul Tower lights in the bokeh background, warm amber sunset rim lighting on his hair and cheek. Shot on ARRI Alexa Mini LF, 50mm lens, f/1.8 shallow depth of field, subtle 35mm film grain, authentic K-drama romance cinematography, no anime, no illustration, no text, no watermark.
```

### 2. 徐道允（서도윤 / Seo Doyun · 森林青綠 `#0d9488`）
- **氣質定位：** 26 歲溫潤沉靜韓劇暖男咖啡師、眼神溫柔卻藏著疲憊與深情
- **Gemini 真人 Prompt：**
```text
Photorealistic live-action Korean drama film still, vertical 9:16 medium close-up portrait of a handsome 26-year-old Korean male actor with soft wavy dark-brown hair, gentle deep-brown eyes, calm tender reassuring smile, refined graceful features, natural skin texture. Wearing a slightly unbuttoned cream-white rolled-sleeve linen shirt under a deep forest-teal canvas barista apron with brass eyelets and dark-brown leather straps, holding a warm ceramic coffee mug subtly repaired with thin golden kintsugi crack lines, wisps of hot coffee steam rising softly. Inside an intimate dimly lit independent Seoul café at dusk with warm tungsten pendant lights and soft window bokeh behind him. Shot on ARRI Alexa Mini LF, 50mm lens, f/1.8 shallow depth of field, subtle 35mm film grain, authentic K-drama cinematography, no anime, no illustration, no text, no watermark.
```

### 3. 姜泰賢（강태현 / Kang Taehyun · 皇家深藍 `#2563eb`）
- **氣質定位：** 28 歲禁慾系冷峻精英男神、細框銀絲眼鏡、氣場銳利而克制
- **Gemini 真人 Prompt：**
```text
Photorealistic live-action Korean drama film still, vertical 9:16 medium close-up portrait of a striking 28-year-old Korean male actor with sharp sculpted jawline, neatly styled sleek jet-black short hair, intense composed dark eyes behind thin silver-wire rectangular glasses, restrained aloof expression, natural skin texture. Wearing a crisp snow-white dress shirt, deep navy-blue silk tie, tailored charcoal-navy wool suit jacket, and a silver cufflink on his left wrist with one edge subtly scorched black. Standing in a quiet modern Seoul villa hallway at twilight with cool blue architectural light and subtle warm rim light reflecting softly on his glasses. Shot on ARRI Alexa Mini LF, 50mm lens, f/1.8 shallow depth of field, subtle 35mm film grain, authentic prestige K-drama thriller-romance cinematography, no anime, no illustration, no text, no watermark.
```

### 4. 白延宇（백연우 / Baek Yeonwoo · 古墨岩灰 `#475569`）
- **氣質定位：** 外貌如 25 歲清冷孤高美男子、帶有古典書卷氣與神秘電影疏離感
- **Gemini 真人 Prompt：**
```text
Photorealistic live-action Korean drama film still, vertical 9:16 medium close-up portrait of an ethereal handsome 25-year-old Korean male actor with fair clear skin, silky neck-length muted ash-silver hair framing his refined face, calm enigmatic cool-grey dark eyes, composed serene expression, natural realistic hair strands and skin texture. Wearing a minimalist charcoal-grey modernised Korean hanbok wrap coat (gaeryang hanbok) with traditional knotted fabric buttons over a dark collar, holding an antique brass kerosene lantern casting a warm golden candlelight glow onto one side of his face against cool shadows. Inside a quiet atmospheric Seoul wooden attic library filled with blurred shelves of antique Korean thread-bound books. Shot on ARRI Alexa Mini LF, 50mm lens, f/1.8 shallow depth of field, subtle 35mm film grain, authentic high-budget K-drama fantasy cinematography, no anime, no illustration, no text, no watermark.
```

---

## 三、第一幕四大 9:16 真實首爾電影空景 Prompt（無人背景）

1. **厚岩洞屋塔房露台清晨（`rooftop_morning`）：**
```text
Photorealistic vertical 9:16 live-action Korean drama establishing shot, empty scene with no people. Authentic old Seoul rooftop flat terrace (oktapbang) in Huam-dong at crisp golden sunrise, weathered concrete parapet, potted green plants, small folding table, panoramic view of Namsan Mountain and Namsan Seoul Tower in soft morning haze. Warm natural sunrise light, shot on ARRI Alexa Mini LF, 35mm lens, subtle film grain, authentic K-drama cinematography, no text.
```
2. **1F 縫隙咖啡館（`cafe_teum`）：**
```text
Photorealistic vertical 9:16 live-action Korean drama interior establishing shot, empty scene with no people. Cosy tucked-away independent Seoul specialty café at dusk, dark walnut espresso counter, glowing warm amber pendant lamps, rain-kissed glass window overlooking a quiet sloping Huam-dong alleyway, shelves of vintage books and ceramic coffee cups. Moody warm Wong Kar-wai meets K-drama lighting, 35mm lens, subtle film grain, no text.
```
3. **厚岩傳統市場（`huam_market`）：**
```text
Photorealistic vertical 9:16 live-action Korean drama location shot, empty narrow street view in warm late-afternoon light. Charming traditional Korean neighbourhood market alley in Seoul, wooden crates of shiny red apples, warm shopfront awnings, soft golden sunlight filtering between old brick buildings. Shot on ARRI Alexa Mini LF, 35mm lens, realistic street documentary cinema texture, no text.
```
4. **閣樓百年書庫（`attic_library`）：**
```text
Photorealistic vertical 9:16 live-action Korean drama interior shot, empty scene with no people. Hidden wooden attic study in an old Seoul brick villa at night, tall dark-wood shelves packed with centuries-old Korean thread-bound books, slanted skylight window streaked with summer rain, an antique brass kerosene lantern glowing warmly on a dark wooden desk beside an inkstone and brush. Rich chiaroscuro film lighting, 35mm lens, subtle film grain, no text.
```

---

## 四、Google Flow（Veo）9:16 真人電影短片動態 Prompt 模板（Image-to-Video，6 秒）

將上方生成的真人定裝照匯入 **Flow** 作起始影格（First Frame），搭配以下 5 種電影鏡頭指令（對應 `EMO_PRESETS`）：

- **`warm`（溫柔微笑＋對視說話）：**
  `Live-action Korean drama 9:16 cinematic shot. Slow intimate camera push-in, the actor looks warmly into the camera with a gentle authentic smile, subtle natural blinking and breathing, soft Seoul rooftop breeze gently moving strands of hair, warm golden-hour lighting, realistic human micro-expressions, 24fps film motion.`
- **`blush`（曖昧心動＋眼神閃躲）：**
  `Live-action Korean drama 9:16 romantic close-up. Shallow depth of field, the actor's gaze softens with subtle shyness, faint natural flush across cheeks and ear tips, glancing down briefly before looking tenderly back at the viewer, soft warm bokeh lights shimmering behind, delicate natural breathing, 24fps film cinema.`
- **`shock`（韓劇喜劇震驚／姜泰賢推眼鏡）：**
  `Live-action Korean drama 9:16 comedy reaction shot. The actor freezes mid-motion, eyes widening in genuine disbelief, sharp subtle double-take turn toward the camera, hand swiftly adjusting his silver-wire glasses with a crisp glint across the lens, authentic Korean drama comedic timing, 24fps cinema.`
- **`magic`（第三至六幕奇幻言靈雨滴靜止）：**
  `Live-action Korean fantasy drama 9:16 cinematic shot. Heavy Seoul night rain outside the glass abruptly freezes motionless mid-air, glowing faint amber-gold droplets suspended in darkness, dramatic blue-and-gold rim light shifting across the actor's solemn protective face, subtle hair movement, breathtaking high-budget film VFX, 24fps.`
- **`idle`（自然待機呼吸循環）：**
  `Live-action Korean drama 9:16 quiet ambient portrait loop. Locked-off steady cinema camera, the actor stands calmly with subtle natural breathing and occasional blinks, soft ambient Seoul evening light and faint breeze shifting clothing fabric, lips relaxed and closed, seamless serene film stillness.`
