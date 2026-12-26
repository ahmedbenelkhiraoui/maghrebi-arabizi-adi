# Judgments of native speakers

Three files, one row per text or per judged error. They hold no text, no name and no free comment of a judge.

## acceptability_250.csv
250 texts: 50 random texts from each natural Latin-script set (MYC Latin, NArabizi, TUNIZI) and 25 Arabic-script QADI texts per country. Four native speakers, one each of Moroccan (MA), Algerian (DZ), Tunisian (TN) and Libyan (LY) Arabic, judged all 250 texts, each in a different random order. The Moroccan judge is an author of the paper. Corpus labels were hidden.

| Column | Meaning |
|---|---|
| text_id | random identifier used in the task |
| corpus, corpus_label | source and its country label |
| corpus_text_id | place in the public file: data row of DATA_CLEANED.csv (myc_latin), line of TUNIZI-Dataset.txt (tunizi), split and sent_id of the Universal Dependencies release (narabizi), tweet number as given (rounded) in the test split of the public Hugging Face copy of QADI, Abdelrahman-Rezk/Arabic_Dialect_Identification (qadi_test); "repeated text" if the same text occurs more than once; empty if not found |
| accepted_XX | answer of judge XX to question 2: yes, no, unsure |
| language_XX | answer of judge XX to question 1 |
| sampling_seed | seed of the random draw |

Question 1: What is the language of the text? Answers: Arabizi, Arabic, French, English, mixed, other.
Question 2: Could a speaker of the dialect of [your country] have written it? Answers: yes (it contains colloquial material that a speaker of [your country] could write naturally, also when it is acceptable in other countries); no (it contains a word or form not used in [your country]); unsure (cannot judge, or no colloquial material in the text).

## errors_60.csv
60 predictions that differ from the corpus label: ten per natural set for DziriBERT (S0-dz) and for the transliteration front-end (C4), seed 42. They cover 59 distinct texts, because one TUNIZI text (line 208) was drawn for both models. Only the Moroccan judge did this task, so each error has one verdict, not four. This judge, an author, saw the text and the predicted country and knew that all 60 were counted as errors. Of 16 answers "no" for which evidence was requested, 3 became "unsure"; the file holds the final answers.

Question (plausible_MA): Could this text come from the proposed country? Answers: yes (colloquial material that a person from this country could write); no (clear evidence against it); unsure (not enough evidence, or a dialect the judge does not master).

## predictions_150.csv
Predictions of DziriBERT (S0-dz) and of the transliteration front-end (C4) for the 150 texts of `acceptability_250.csv` from the natural sets. Each model has five seeds, so there are 750 predictions per model and 1,500 in total. The `text_id` is the same as in `acceptability_250.csv`. The columns `S0-dz_seed42` to `C4_seed2026` give the predicted country (MA, DZ, TN, LY).

A prediction that differs from `corpus_label` is a counted error. These are the denominators of Section 5.9 of the paper: 143 for S0-dz and 360 for C4. For each counted error, read the answer `accepted_XX` of the speaker of the predicted country XX. For S0-dz 44 are accepted (30.8%) and 47 rejected (32.9%); for C4 127 (35.3%) and 148 (41.1%). The other answers are unsure.

The 95% intervals in the paper are percentile bootstrap intervals: 10,000 resamples of texts within each corpus, with the five seeds of a text kept together. The percentages are exact. Limits recomputed from this file can differ from the printed ones by a few tenths of a percentage point, because the random draws depend on the order of the rows.

## Limits
One judge per dialect, so differences between dialects cannot be separated from differences between judges. The judgments are a pilot, not a multi-label gold standard.

## Instructions as shown to the judges (Arabic)
Acceptability task. The four versions differ only in the country name, written here as [البلد]. The name of the researcher is replaced by [الباحث].

> لغة النص وقبوله في لهجتك  
> اقرأ كل نص وأجب عن سؤالين: ما لغة النص؟ وهل يمكن أن يكتبه شخص يتكلم لهجة [البلد]؟ النصوص من مصادر مختلفة، وقد لا تكون من بلدك. احكم على لهجتك فقط، ولا تحاول تخمين بلد الكاتب.  
> السؤال الأول: اللغة (language)  
> Arabizi : عربية (عامية أو فصحى) مكتوبة بالحروف اللاتينية، بأرقام مثل 3 و 7 أو بدونها. مثال: labas 3lik  
> Arabic : عربية مكتوبة بالحروف العربية، عامية كانت أو فصحى. مثال: لاباس عليك  
> French : فرنسية فقط. مثال: merci beaucoup  
> English : إنجليزية فقط. مثال: good morning  
> mixed : لغتان أو طريقتان في الكتابة داخل النص نفسه: عربية أو عربيزي مع كلمة فرنسية أو إنجليزية واحدة على الأقل، أو حروف عربية مع عربيزي. مثال: labas 3lik mon ami  
> other : لغة أخرى، أو أسماء ورموز فقط، أو نص لا يكفي لتحديد اللغة.  
> أسماء الأشخاص والأماكن والتطبيقات والوسوم والرموز التعبيرية لا تغيّر اللغة. والكلمة الأجنبية التي أصبحت جزءًا من العامية وتُكتب بطريقتها لا تجعل النص mixed.  
> السؤال الثاني: القبول في لهجة [البلد] (acceptable_XX)  
> yes : في النص كلام عامي، ويمكن أن يكتبه متكلم من [البلد] بشكل طبيعي. يبقى الجواب yes حتى لو كان النص مقبولًا في بلدان أخرى أيضًا.  
> no : في النص كلمة أو صيغة لا يستعملها أهل [البلد]. اكتبها في الملاحظات إن أمكن.  
> unsure : لا تستطيع الحكم، أو لا يوجد في النص أي كلام عامي (فصحى فقط، فرنسية أو إنجليزية فقط، أسماء أو رموز فقط). في الحالة الثانية اكتب في الملاحظات: لا لهجة.  
> فكّر في كل مناطق بلدك، وليس في مدينتك فقط. ولا تعتمد على طريقة الإملاء وحدها، لأنها تختلف من شخص إلى آخر.  
> قبل أن تبدأ، املأ من فضلك الورقة الصغيرة «معلومات المشارك».  
> قواعد عامة  
> 1. اعمل بمفردك، ولا تناقش النصوص مع أي مشارك آخر قبل أن ينتهي الجميع.  
> 2. احكم على النص كما هو. لا تبحث عنه في الإنترنت، ولا تستعمل مترجمًا آليًا أو برنامج محادثة ذكيًا.  
> 3. اختر الإجابة من القائمة المنسدلة. الخلايا الصفراء هي الخلايا المطلوبة التي لم تُملأ بعد.  
> 4. عدم التأكد إجابة مقبولة. إذا لم تستطع الحكم فاختر unsure، ولا تخمّن.  
> 5. لا تغيّر المعرّف أو النص أو ترتيب الأسطر.  
> 6. الكلمات USER و URL و NUM رموز حلّت محل أسماء وروابط وأرقام. تجاهلها عند الحكم.  
> 7. النصوص مكتوبة من مستعملين حقيقيين، وقد يحتوي بعضها على أخطاء أو كلام غير لائق.  
> 8. الملف خاص بهذه الدراسة. لا تنشره ولا ترسله إلى أي شخص آخر، واحذف نسختك بعد التسليم.  
> 9. يمكنك العمل على عدة مراحل. احفظ الملف بصيغة xlsx وبالاسم نفسه، ثم أعده إلى [الباحث].  

Error task.

> هل البلد المقترح ممكن؟  
> اقترح نظام آلي بلدًا لكل نص. السؤال: هل يمكن أن يأتي هذا النص من البلد المقترح؟ لا تحاول تحديد البلد الحقيقي، ولا تفترض أن الاقتراح صحيح أو خاطئ.  
> الإجابة (plausible)  
> yes : يوجد في النص كلام عامي يمكن أن يكتبه شخص من البلد المقترح.  
> no : يوجد دليل واضح ضد البلد المقترح: كلمة أو صيغة لا تُستعمل فيه. اكتبها في الملاحظات.  
> unsure : لا يوجد دليل كافٍ، أو يتطلب الحكم معرفة لهجة لا تتقنها.  
> أجب بـ yes أو no فقط عند وجود دليل واضح. عندما يكون البلد المقترح غير بلدك ولا تعرف استعمال الكلمة هناك، فاختر unsure. إذا كان النص فرنسيًا أو إنجليزيًا فقط، فاختر unsure واكتب: ليس عربيزي.  
> قواعد عامة  
> 1. اعمل بمفردك، ولا تناقش النصوص مع أي مشارك آخر قبل أن ينتهي الجميع.  
> 2. احكم على النص كما هو. لا تبحث عنه في الإنترنت، ولا تستعمل مترجمًا آليًا أو برنامج محادثة ذكيًا.  
> 3. اختر الإجابة من القائمة المنسدلة. الخلايا الصفراء هي الخلايا المطلوبة التي لم تُملأ بعد.  
> 4. عدم التأكد إجابة مقبولة. إذا لم تستطع الحكم فاختر unsure، ولا تخمّن.  
> 5. لا تغيّر المعرّف أو النص أو ترتيب الأسطر.  
> 6. الكلمات USER و URL و NUM رموز حلّت محل أسماء وروابط وأرقام. تجاهلها عند الحكم.  
> 7. النصوص مكتوبة من مستعملين حقيقيين، وقد يحتوي بعضها على أخطاء أو كلام غير لائق.  
> 8. الملف خاص بهذه الدراسة. لا تنشره ولا ترسله إلى أي شخص آخر، واحذف نسختك بعد التسليم.  
> 9. يمكنك العمل على عدة مراحل. احفظ الملف بصيغة xlsx وبالاسم نفسه، ثم أعده إلى [الباحث].  

## Licence
The judgments and predictions in this folder are under the Creative Commons Attribution 4.0 International licence (CC BY 4.0, see LICENSE). The texts belong to their corpora and are not included.
