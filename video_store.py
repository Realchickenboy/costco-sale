#!/usr/bin/env python3
"""매장 가격표 영상에서 사람이 읽어 적은 TSV(video/*.tsv)를 store_data.json으로 변환. 종료일이 지난 품목은 제외."""
import csv, json, os, re, datetime
H=os.path.dirname(os.path.abspath(__file__)); KST=datetime.timezone(datetime.timedelta(hours=9))
today=datetime.datetime.now(KST).date()
CATS=[("정육·수산·신선",r"사과|아보카도|레몬|고구마|마늘|루꼴라|카이피라|건가지|명란|장조림|닭 가슴살|버팔로|어묵|크래미|골뱅이|꽁치|번데기|다시마|사골|한우|햄|돈까스|부채살|양고기|우삼겹|가자미|감홍|토마토|자몽|수박|소시지|비엔나|베이컨|닭가슴살"),
("가공·간편식",r"닭갈비|밀키트|치킨|순살|피자|우동|쫄면|칼국수|막국수|라면|볶음면|추어탕|설농탕|석박지|청국장|스프|햇반|약밥|흑미밥|쌀|찹|현미|체질|낫또|맥스봉|고구마|육수|치킨스톡|쯔유|올리브|마시멜로|그래놀라|빼빼로|보름달|떡|호두과자|마카다미아|크림치즈|요거트|엔요|김치|핫도그|함박|짬뽕|만두|교자|볶음밥|곰탕|육개장|카레|낙곱새|케익|치즈|젤리|초콜릿|칩|프로틴|쉐이크|정과|스파게티|링귀니|소스|드레싱|코코넛오일|옥수수유|누텔라|매실청|오징어|육포|태양의 맛|푸레이크|브이스틱|꿀오랑|먼투썬|믹스 바|참기름|멸치|액젓|웨하스|쿠크다스|빵|구미|트러플|부대찌개|고추장|스틱바|하겐|슈퍼그레인|명태|간장|디포리|멀치|닭껍질|천일염|부침가루|오트밀|양념|캐슈|크런치|포도씨유|파로|비빔밥|불가리스"),
("음료·커피",r"주스|두유|수염차|소다|스프라이트|라떼|모카(?!빵)|쌍화차|홍삼|전해질|코코컵|아이스티|말차|밀크티|이온음료|넥타|커피|흑맥주|산지오베제|율무차|맥주|사이다|보리차|드링킹|아메리카노|까베르네|리오하|와인"),
("생활·세제",r"유연제|세탁|세정제|수세미|티슈|타월|호일|필터|버블|로션|세제|부스터|건전지|장갑|린트롤러|청소포|표백제|변기|화장지|핫팩|치약|오랄린스|샴푸|트리트먼트|기저귀|맥시슬림|제모기|염모제|핸드크림|소화기|워셔|선 메이트|지우개패드|칫솔|바디워시|클리너|섬유유연|탈취제"),
("반려동물",r"츄르|쥬레|애견|비스트로|사료|뉴트리트릿|동결건조"),("의류·잡화",r"양말|브라|티셔츠|베스트|슬립온|가방|부츠"),
("가전·침구",r"보이러|토퍼|찜기|냉온풍기|프라이팬|베개|온풍기|히터|가습기|블렌더|청소기|밥솥|마사지기"),
("뷰티·건강",r"비타민|에센스|크림|세럼|콜라겐|가바|밀크씨슬|에듀샷|면도기|앰플|피지오겔|오큐비전|오메가3|효소"),("주방·수납·가구",r"보온보냉병|서랍장|지퍼백|냉장백|다리미|의자|쿠션|슬라이서|탈수기")]
PRE=[("음료·커피",r"콤부차|샤도네이|캐모마일티"),("가공·간편식",r"케찹|케첩|햄프씨드|된장|쥐포|후르츠 거셔스"),("정육·수산·신선",r"로메인|양상추"),
("뷰티·건강",r"유산균|옥타코사놀|루테인|클렌저|정샘물"),("생활·세제",r"구강청결제"),("가전·침구",r"에어프라이어"),("의류·잡화",r"상하의|운동화")]  # 2026-11-30 오분류 보완
PRE+=[("음료·커피",r"탄산수|콜라|펩시|고량주|우베라떼"),("가공·간편식",r"롤앤고|땅콩|기버터|리챔|스팸|약과|부각|캔디|스키틀즈|쌈장|선물세트|사골육수|흑미|15곡"),
("의류·잡화",r"재킷|탱크|내의"),("주방·수납·가구",r"꼬꼬떼|밀폐용기"),("가전·침구",r"드라이어|외장하드"),("뷰티·건강",r"아스타잔틴"),("생활·세제",r"오버나이트")]  # 2026-12-07 오분류 보완
PRE+=[("생활·세제",r"비누|매직랩|프레스앤씰"),("가공·간편식",r"누룽지|잡채|껌|탕수육|피넛|샌드위치|발사믹|타르트|칠리|단백질"),("음료·커피",r"리얼프룻|드립백|미숫가루"),("정육·수산·신선",r"쪽갈비|찜닭|버섯채소|해초"),("뷰티·건강",r"이뮨|쌍화진액|위건강|스피루리나|흑염소|혈압계"),("주방·수납·가구",r"세라믹")]  # 2026-12-08 오분류 보완
def cat(n):
    for c,p in PRE:
        if re.search(p,n): return c
    for c,p in [CATS[3],CATS[4],CATS[5],CATS[6],CATS[2],CATS[0],CATS[1],CATS[7],CATS[8]]:
        if re.search(p,n): return c
    return "기타"
n=lambda s:int(s) if s and s.strip() else None
items=[];dropped=0
for v in json.load(open(os.path.join(H,"video","videos.json"),encoding="utf-8")):
    for r in csv.DictReader(open(os.path.join(H,"video",v["tsv"]),encoding="utf-8"),delimiter="\t"):
        end=r["end"] or None
        if end and datetime.date.fromisoformat(end)<today: dropped+=1; continue
        m,s=map(int,r["t"].split(":")); reg,d,sale=n(r["regular"]),n(r["discount"]),n(r["sale"])
        items.append(dict(code=r["code"],name=r["name"],category=cat(r["name"]),regular_price=reg,discount=d,sale_price=sale,
          discount_rate=round(d/reg*100,1) if reg and d else None,start=end and r["start"][5:].replace("-","."),end=end and end[5:].replace("-","."),
          source=v["source"],url=f'https://www.youtube.com/watch?v={v["id"]}&t={m*60+s}s',video_time=r["t"],image=None,
          status="미확인" if r["flag"].strip() else "확인",note=r["flag"].strip() or None))
# 방문자 직접 확인 제보(video/manual.tsv): 영상 타임스탬프 없음. 종료일이 없으면 확인일(seen)+14일 지나면 제외
mp=os.path.join(H,"video","manual.tsv")
if os.path.exists(mp):
    for r in csv.DictReader(open(mp,encoding="utf-8"),delimiter="\t"):
        end=r["end"] or None; seen=datetime.date.fromisoformat(r["seen"])
        if (end and datetime.date.fromisoformat(end)<today) or (not end and (today-seen).days>14): dropped+=1; continue
        reg,d,sale=n(r["regular"]),n(r["discount"]),n(r["sale"])
        items.append(dict(code=r["code"],name=r["name"],category=cat(r["name"]),regular_price=reg,discount=d,sale_price=sale,
          discount_rate=round(d/reg*100,1) if reg and d else None,start=r["start"][5:].replace("-",".") if r["start"] else None,end=end and end[5:].replace("-","."),
          source=r["source"],url=None,video_time=None,image=None,manual=True,seen=r["seen"],
          status="미확인" if r["flag"].strip() else "확인",note=r["flag"].strip() or None))
ends=[i["end"] for i in items if i["end"]]
out=dict(updated=datetime.datetime.now(KST).strftime("%Y-%m-%d %H:%M KST"),count=len(items),dropped_expired=dropped,
  period=[min(i["start"] for i in items if i["start"]),max(ends)] if ends else None,
  sources=json.load(open(os.path.join(H,"video","videos.json"),encoding="utf-8")),items=items)
json.dump(out,open(os.path.join(H,"store_data.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("매장",len(items),"개 (만료 제외",dropped,")")
