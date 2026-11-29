# Instagram हर दूसरे दिन ऑटो-पोस्ट

यह सेटअप GitHub पर मुफ़्त में चलता है। रोज़ सुबह 10:00 बजे (IST) एक जाँच होती है। अगर पिछली पोस्ट को 2 दिन हो गए हैं, तो `posts/` फ़ोल्डर की अगली इमेज उसके caption के साथ Instagram पर पोस्ट हो जाती है।

## 1. Instagram अकाउंट तैयार करें (एक बार)
1. Instagram ऐप में Settings, फिर Account type and tools, फिर **Switch to Professional account** (Business या Creator) चुनें।
2. उस अकाउंट को किसी **Facebook Page** से जोड़ें (Page की Settings में Linked accounts, फिर Instagram)।

## 2. Meta से ID और Token लें (एक बार)
1. https://developers.facebook.com पर जाएँ, **My Apps**, फिर **Create App** (टाइप: Business) बनाएँ।
2. **Graph API Explorer** खोलें, अपना ऐप चुनें, ये permissions जोड़ें:
   `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`, `business_management`। फिर **Generate Access Token** दबाएँ।
3. Token को लंबी अवधि का बनाएँ: **Access Token Debugger** में **Extend Access Token** दबाएँ (60 दिन वाला user token मिलेगा)।
4. Explorer में यह चलाएँ: `me/accounts?fields=name,access_token,instagram_business_account`
   - जो `access_token` आपके Page के सामने है, वही **IG_ACCESS_TOKEN** है (लंबी अवधि वाले token से बना Page token expire नहीं होता)।
   - `instagram_business_account.id` ही **IG_USER_ID** है।

## 3. GitHub पर लगाएँ
1. GitHub पर एक **public** repository बनाएँ (Instagram को इमेज का public link चाहिए, इसलिए public ज़रूरी है)।
2. इस फ़ोल्डर की सारी फ़ाइलें (`.github` फ़ोल्डर समेत) उसमें upload करें।
3. Repo की **Settings, Secrets and variables, Actions** में दो secrets जोड़ें: `IG_USER_ID` और `IG_ACCESS_TOKEN`।
4. **Actions** टैब में workflow चालू करें। टेस्ट के लिए "Instagram alternate-day post" खोलकर **Run workflow** दबाएँ और `force` में `1` डालें, पहली पोस्ट तुरंत हो जाएगी।

## 4. कंटेंट कैसे डालें
- `posts/` में नंबर के क्रम में फ़ाइलें डालें: `002.jpg` और उसका caption `002.txt`, फिर `003.jpg` + `003.txt`, आदि।
- इमेज JPEG हो तो बेहतर, और ratio 4:5 (1080x1350) से 1.91:1 के बीच हो।
- जो पोस्ट हो चुकी हैं उनका रिकॉर्ड `state.json` में अपने आप रहता है, कुछ दोबारा पोस्ट नहीं होगा।
- Queue ख़ाली होने पर कुछ पोस्ट नहीं होगा, बस नई इमेज डाल दें।

## समय या अंतराल बदलना
- समय: `.github/workflows/instagram.yml` में `cron: "30 4 * * *"` बदलें (समय UTC में होता है, IST से 5:30 घंटे कम)। जैसे शाम 7 बजे IST के लिए `"30 13 * * *"`।
- अंतराल: workflow के `env` में `INTERVAL_DAYS: 3` जोड़ दें।

ध्यान दें: GitHub का शेड्यूल कभी-कभी 5 से 30 मिनट लेट चलता है। Reels/वीडियो और carousel इस वर्ज़न में नहीं हैं, ज़रूरत हो तो जोड़े जा सकते हैं।
