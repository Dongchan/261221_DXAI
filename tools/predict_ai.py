# AI 예측(Claude, 제작 시점 2026-12-21). 2026-02-24 공지(실제로 얼어 버스가 못 간 구간), 그날의 시간별 날씨(Open-Meteo),
# 정류장 고도, 공지에 걸려 있던 시간을 Claude가 읽고 구간마다 '얼기 쉬운 정도'(v 1~3)와 까닭을 판단했다.
# 하루치 자료로 만든 판단이라 정확도는 검증하지 않았다. 실제 서비스에서는 로컬 LLM 등이 새 공지와 예보를 읽어 실시간으로 예측한다.
SECTION_AI = {
 "S01": {"name": "내동초등학교 ~ 배재대학교", "en": "Nae-dong Elementary School – Pai Chai University", "v": 3, "tag": "고도차 50m 오르막", "tag_en": "50 m climb"},
 "S02": {"name": "한국폴리텍대학 ~ 대주파크빌", "en": "Korea Polytechnic – Daeju Parkvil Apts.", "v": 2, "tag": "고도차 23m", "tag_en": "23 m climb"},
 "S03": {"name": "등골 ~ 기성농협", "en": "Deunggol – Giseong Nonghyup", "v": 3, "tag": "늦게까지 풀리지 않음", "tag_en": "slow to clear"},
 "S04": {"name": "판암동성당 ~ 판암역네거리", "en": "Panam Catholic Church – Panam Stn. Intersection", "v": 2, "tag": "고도차 23m", "tag_en": "23 m climb"},
 "S05": {"name": "은어송마을5단지 ~ 6단지", "en": "Euneosong Village Apts. 5 – 6", "v": 1, "tag": "일찍 풀림", "tag_en": "cleared early"},
 "S06": {"name": "성북1통 ~ 국립대전숲체원", "en": "Seongbuk 1-tong – National Daejeon Forest Center", "v": 3, "tag": "가장 높은 구간, 하루 내내 걸림", "tag_en": "highest section, closed all day"},
 "S07": {"name": "문화동 주공3단지후문 ~ 산성시장", "en": "Munhwa-dong Jugong Apts. 3 – Sanseong Market", "v": 2, "tag": "고도차 25m", "tag_en": "25 m climb"},
 "S08": {"name": "안영동 검바위마을 ~ 샛고개 ~ 한마음아파트", "en": "Geombawi Village – Saetgogae Pass – Hanmaeum Apts.", "v": 3, "tag": "고개, 고도차 64m", "tag_en": "mountain pass, 64 m climb"},
 "S09": {"name": "용계동 ~ 용계2통", "en": "Yonggye-dong – Yonggye 2-tong", "v": 3, "tag": "하루 내내 풀리지 않음", "tag_en": "stayed closed all day"},
 "S10": {"name": "충남대 산학연 ~ 충남대 도서관", "en": "CNU Industry-Academia Bldg. – CNU Library", "v": 2, "tag": "고도차 21m", "tag_en": "21 m climb"},
 "S11": {"name": "계산동 ~ 밀머리네거리", "en": "Gyesan-dong – Milmeori Intersection", "v": 3, "tag": "하루 내내 풀리지 않음", "tag_en": "stayed closed all day"},
 "S12": {"name": "오월드회전교차로 ~ 오월드", "en": "O-World Roundabout – O-World", "v": 3, "tag": "고도 120m 이상", "tag_en": "above 120 m"},
 "S13": {"name": "천동초등학교 ~ 천동휴먼시아", "en": "Cheondong Elementary School – Cheon-dong Humansia", "v": 2, "tag": "고도차 23m", "tag_en": "23 m climb"},
 "S14": {"name": "대동1통 ~ 금탄동종점", "en": "Dae-dong 1-tong – Geumtan-dong Terminal", "v": 2, "tag": "낮은 평지인데도 6번 걸림", "tag_en": "low and flat, yet listed 6 times"},
 "S15": {"name": "괴곡동 고리골", "en": "Goegok-dong Gorigol", "v": 2, "tag": "늦게까지 풀리지 않음", "tag_en": "slow to clear"},
 "S16": {"name": "대전치유의숲", "en": "Daejeon Healing Forest", "v": 3, "tag": "고도 180m, 늦게까지 풀리지 않음", "tag_en": "180 m, slow to clear"},
 "S17": {"name": "둔산소방서 ~ 동산아파트입구", "en": "Dunsan Fire Station – Dongsan Apts. Entrance", "v": 2, "tag": "늦게까지 풀리지 않음", "tag_en": "slow to clear"},
}
# 날씨 조건의 단계(0~3). Claude가 지난겨울 90일의 시간별 날씨와 결빙 공지 11일을 맞대어 고른 기준(tools/history.py). 근거: 2026-02-24 10~12시에 기온 1.4 → -0.4℃, 눈 1.5cm, 습도 91%에서 19개 노선이 걸렸다.
MATRIX = {
 "levels": [
  {"c": 0, "ko": "얼 조건이 아님", "en": "No icing conditions"},
  {"c": 1, "ko": "젖은 노면이 차가워지는 중", "en": "Wet roads cooling down"},
  {"c": 2, "ko": "그늘·오르막부터 얼 수 있음", "en": "Shaded and uphill sections may freeze"},
  {"c": 3, "ko": "2월 24일과 같은 조건: 눈·비가 내리며 0℃ 안팎", "en": "Same as 24 Feb: snow or rain falling near 0°C"}],
 "rules_ko": ["언 강수 = 눈, 또는 1℃ 이하에서 내린 비", "3단계: 기온 1℃ 이하이고 지금 언 강수가 내림, 또는 0℃ 이하이고 앞선 24시간에 언 강수", "2단계: 기온 2℃ 이하이고 앞선 24시간에 언 강수, 또는 0℃ 이하이고 앞선 24시간에 비", "1단계: 기온 4℃ 이하이고 비가 왔거나 습도 85% 이상"],
 "rules_en": ["Frozen precipitation = snow, or rain falling at 1°C or below", "Level 3: at or below 1°C with frozen precipitation falling, or at or below 0°C with frozen precipitation in the last 24 h", "Level 2: at or below 2°C with frozen precipitation in the last 24 h, or at or below 0°C with rain in the last 24 h", "Level 1: at or below 4°C with recent rain or humidity of 85% or more"],
}
MODEL_NOTE = "Claude(제작 시점)가 지난겨울 결빙 공지 11건, 시간별 날씨, 정류장 고도를 읽고 만든 판단입니다. 한 겨울의 자료입니다. 실제 서비스에서는 로컬 LLM 등이 새 공지와 예보를 읽어 실시간으로 예측할 수 있습니다."
