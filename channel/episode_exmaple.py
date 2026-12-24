# أمثلة سريعة للتشغيل:

# تركيب صوت فصل واحد بس (اختبار سريع):
# python step1_mux_voice.py -v Dev.mp4 -a audio01.wav -o part1.mp4

# تجميع الفصول مع الانترو والأوترو (لو الفصول جاهزة بالصوت):
# python step2_concat_episode.py --parts part1.mp4 part2.mp4 --intro intro.mp4 --outro outro.mp4 -o merged.mp4

# أو لو الفصول لسه صامتة في فولدرات videos/ و audio/:
# python step2_concat_episode.py --videos-dir videos --audios-dir audio --intro intro.mp4 --outro outro.mp4 -o merged.mp4

# تركيب الموسيقى التصويرية على merged.mp4 (بداية من الثانية 7 وقص آخر 20 ثانية من كل تكرار):
# python step3_add_bgm.py --bgm InThisMoment.mp3 --video merged.mp4 --bgm-start 7 --trim-end 20 -o final_ep7.mp4

# أو لو عايز تشغل السلسلة كلها بأمر واحد من غير ما تبعت فيديو مجمّع:
# python step3_add_bgm.py --bgm InThisMoment.mp3 --videos-dir videos --audios-dir audio --intro intro.mp4 --outro outro.mp4 --bgm-start 7 --trim-end 20 -o final_ep7.mp4