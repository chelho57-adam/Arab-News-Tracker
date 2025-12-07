"""
수집된 뉴스 데이터를 분석하여 기업명과 실제 사회 이슈를 추출하는 스크립트
"""
import os
import json
import re
from collections import Counter
from datetime import datetime, timedelta
from config import ARAB_COUNTRIES, MAJOR_COUNTRIES, DATA_DIR

# 한국어 기업명 패턴 (주식회사, (주), Co., Ltd 등)
COMPANY_PATTERNS = [
    r'[가-힣]+(?:주식회사|\(주\)|\(유\)|\(합\)|\(사\)|Co\.|Ltd\.|Corp\.|Inc\.)',
    r'[A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)*(?:\s+(?:Co\.|Ltd\.|Corp\.|Inc\.|Group|Company))',
    r'[가-힣]+(?:그룹|기업|회사|공사|공단|은행|증권|보험|제약|화학|전자|에너지|건설|항공|통신)',
]

class NewsAnalyzer:
    def __init__(self):
        self.data_dir = DATA_DIR
        
    def extract_companies(self, text):
        """텍스트에서 실제 기업명 추출 (일반 단어 및 조사기업 제외)"""
        companies = set()
        
        # 우선순위: 전체 기업명을 먼저 직접 검색
        priority_companies = [
            '대웅제약', '한국타이어', '넥센타이어', '금호타이어', '베스핀글로벌', '퓨처플레이',
            '현대차', '현대자동차', '현대건설', '삼성물산', '대우건설', 'GS건설',
            '삼성전자', 'LG전자', 'SK하이닉스', '현대중공업', '대우조선해양', '삼성중공업',
            '쿠랜드게임즈', '한국항공우주산업', '한화에어로스페이스', 'LIG넥스원', '한화시스템',
            'STX엔진', 'STX조선해양', '아시아나항공', '한국전력', '한국가스공사', '한국석유공사'
        ]
        
        for priority_company in priority_companies:
            if priority_company in text:
                companies.add(priority_company)
        
        # 제외할 조사기업/통신사 목록
        excluded_companies = [
            '로이터', 'Reuters', '로이터통신', 'AP통신', 'AFP통신', '연합뉴스', '뉴시스','KBS뉴스', 'KBS제보', 'CBS노컷뉴스',
            '조선일보', '중앙일보', '동아일보', '한겨레', '한국일보', '매일경제', '조선비즈',
            '블룸버그', 'Bloomberg', '다우존스', 'Dow Jones', '워싱턴포스트', '뉴욕타임스', 'AFP', 'WSJ'
        ]
        
        # 제외할 일반 단어 목록 (실제 기업명이 아닌 일반 명사)
        excluded_generic_terms = [
            '중소기업', '대기업', '방산기업', '건설기업', '한국항공', '성공사', '참가기업',
            '석유기업', '폐회사', '선두기업', '건강보험', '재생에너지', '자회사', '국영기업',
            '정보통신', '대통령실통신', '구로공단', '방송통신', '과학기술정보방송통신', '신에너지',
            '기업', '회사', '공단', '공사', '은행', '증권', '보험', '제약', '화학', '전자',
            '에너지', '건설', '항공', '통신', '그룹', '기업체', '법인', '주식회사', '유한회사',
            '합자회사', '합명회사', '공기업', '민간기업', '외국기업', '국내기업', '글로벌기업', '기반전력', '핀테크',
            'AI가', 'AI를', 'AI는', 'AI의', 'AI와', 'AI로', 'AI에', 'AI도', 'AI만', 'AI까지', 
            'SNS에서', 'SNS에', '절차', '수차', '인종차', '참석차', '방문차', '출장차', '회의차', '스포츠유틸리티차', '완성차'
            'UXO이었다', 'UXO였다', 'UXO이다', 'SUV나', 'UAE다', 
            # 추가 제외 단어
            'UN군', 'AP뉴시스레바논', 'AP뉴시스그', '자동차', '표현하기조차',
            'AI협력', 'ICA공동행사', 'LNG선', '청정에너지', '기후에너지', '수전력',
            'UAE아산소화기병원', 'KAL기', '도메인네임시스템',
            'CNN이', 'CNN방송', '인정액화천연가스', '지속가능에너지', '스마트에너지',
            'TV채널', 'TV방송', '디스플레이', 'AI학습', 'KBS뉴스', 'KBS제보', 'CBS노컷뉴스'
        ]
        
        # 제외할 일반 영문 약어 (AI, IT, PC, TV 등)
        excluded_abbreviations = [
            'AI', 'IT', 'PC', 'TV', 'CEO', 'CTO', 'CFO', 'CIO', 'HR', 'PR', 'R&D', 'QA', 'QC',
            'API', 'UI', 'UX', 'VR', 'AR', 'MR', 'IoT', '5G', '4G', '3G', 'WiFi', 'GPS', 'NFC',
            'DNA', 'RNA', 'FDA', 'WHO', 'UN', 'EU', 'NATO', 'OECD', 'IMF', 'WTO', 'UNESCO',
            'KPI', 'ROI', 'B2B', 'B2C', 'C2C', 'O2O', 'IPO', 'M&A', 'ETF', 'MOU', 'CODE', 'UAE', 
            'SNS', 'AFP', 'MENA', 'PKK', 'NMC', 'ICT', 'WSJ', 'EDEX', 'BIBAN', 'EXPO', 'G20', 'G7',
            'WRC', 'FIFA', 'UEFA', 'NBA', 'NFL', 'MLB', 'KBO', 'EPL', 'BTS', 'K-POP',
            'CNN', 'ICA', 'LNG', 'KAL', 'DNS', 'UAE', 'SUV'
        ]
        
        # 허용할 실제 기업명 약어만 (명시적으로 허용)
        # 대부분의 영문 약어는 기구/단체 약자이므로 매우 제한적으로 허용
        allowed_company_abbreviations = [
            # 한국 기업
            'KAI', 'LG', 'SK', 'GS', 'CJ', 'STX',
            # 아랍권 기업
            'ADNOC', 'SABIC', 'STC', 'Zain',
            # 국제 기업 (주요 기업만)
            'BP', 'BMW', 'IBM', 'HP', 'GE', 'GM', 'AT&T', 'JPM', 'HSBC'
        ]
        
        for pattern in COMPANY_PATTERNS:
            matches = re.findall(pattern, text)
            for match in matches:
                match_clean = match.strip()
                # 조사 제거 (AI가 -> AI, AI를 -> AI 등)
                for particle in ['가', '를', '은', '는', '의', '와', '과', '로', '으로', '에', '에서', '도', '만', '까지', '부터', '제보', '뉴스']:
                    if match_clean.endswith(particle) and len(match_clean) > len(particle):
                        match_clean = match_clean[:-len(particle)]
                
                # 제외 목록 확인
                is_excluded = (
                    any(excluded.lower() in match_clean.lower() for excluded in excluded_companies) or
                    any(excluded.lower() in match_clean.lower() for excluded in excluded_generic_terms) or
                    match_clean in excluded_generic_terms or
                    match_clean.upper() in excluded_abbreviations or
                    match_clean.endswith('기업') or
                    (match_clean.endswith('회사') and len(match_clean) <= 3)  # 너무 짧은 "XX회사" 제외
                )
                if not is_excluded and len(match_clean) >= 2:
                    companies.add(match_clean)
        
        # 아랍권 및 국제 기업명 키워드 (실제 기업명만)
        common_companies = [
            # 한국 주요 기업
            '삼성전자', '삼성', 'LG전자', 'LG', '현대자동차', '현대차', '현대', 'SK하이닉스', 'SK', 
            '롯데', '한화', '두산', 'GS', 'CJ', '포스코',
            # 방산/항공 기업
            'KAI', '한국항공우주산업', '한화에어로스페이스', 'LIG넥스원', '한화시스템',
            # 엔진/조선 기업
            'STX엔진', 'STX', 'STX조선해양', '현대중공업', '대우조선해양', '삼성중공업',
            # 게임/IT 기업
            '쿠랜드게임즈', '쿠랜드', '넥슨', '넷마블', 'NC소프트', '카카오게임즈',
            '베스핀글로벌', '퓨처플레이',
            # 제약/바이오 기업
            '대웅제약', '한국타이어', '넥센타이어', '금호타이어',
            # 아랍권 기업
            '아람코', '사우디 아람코', 'Saudi Aramco', 'ADNOC', 'Qatar Energy', 
            'SABIC', 'Ma\'aden', 'Emirates', 'Etisalat', 'STC', 'Zain',
            # 국제 기업
            'ExxonMobil', 'Shell', 'BP', 'Total', 'Chevron', 'Gazprom',
            'Apple', 'Microsoft', 'Google', 'Amazon', 'Tesla',
            # 건설/인프라 (실제 기업명)
            '현대건설', '삼성물산', '대우건설', 'GS건설', '한진', '아시아나항공',
            # 에너지 (실제 기업명)
            '한국전력', '한국가스공사', '한국석유공사'
        ]
        
        # common_companies를 긴 것부터 짧은 것 순으로 정렬 (전체 기업명 우선)
        sorted_companies = sorted(common_companies, key=len, reverse=True)
        
        for company in sorted_companies:
            if company.lower() in text.lower() or company in text:
                # 제외 목록 확인
                if not any(excluded.lower() in company.lower() for excluded in excluded_companies + excluded_generic_terms):
                    companies.add(company)
        
        # 추가: 실제 기업명 패턴 (영문+숫자 조합, 특정 형식 등)
        # 예: KAI, STX엔진, 쿠랜드게임즈, 현대중공업, 삼성SDI 등
        
        # 패턴 1: 영문 대문자 약어 (매우 제한적으로 - 허용 목록에 있는 기업명만)
        # 대부분의 영문 약어는 기구나 단체 약자이므로 제외
        # 허용 목록에 명시적으로 있는 경우만 추가
        uppercase_pattern = r'\b[A-Z]{2,}(?:\s+[A-Z]+)?\b'
        uppercase_matches = re.findall(uppercase_pattern, text)
        for match in uppercase_matches:
            match_clean = match.strip().upper()
            # 제외 약어 확인 (엄격하게)
            if match_clean in excluded_abbreviations:
                continue
            # 허용 목록에 있는 경우만 추가 (실제 기업명만)
            # 그 외의 모든 영문 약어는 제외 (기구/단체 약자일 가능성이 높음)
            if match_clean in allowed_company_abbreviations:
                companies.add(match_clean)
        
        # 패턴 2: 영문 + 한글 조합 (예: STX엔진, KAI 등)
        # 단, 제외 단어 패턴 확인
        mixed_pattern = r'\b[A-Z]{2,}[가-힣]+(?:엔진|게임즈|시스템|테크|소프트|바이오|제약|화학|전자|건설|물산|에너지|석유|가스|전력)?\b'
        mixed_matches = re.findall(mixed_pattern, text)
        for match in mixed_matches:
            match_clean = match.strip()
            # 제외 단어 확인
            is_excluded = (
                any(excluded in match_clean for excluded in excluded_generic_terms) or
                match_clean in excluded_generic_terms or
                any(excluded.lower() in match_clean.lower() for excluded in excluded_companies) or
                # 특정 제외 패턴
                '뉴시스' in match_clean or
                '소화기병원' in match_clean or
                '도메인네임시스템' in match_clean or
                '액화천연가스' in match_clean or
                '청정에너지' in match_clean or
                '기후에너지' in match_clean or
                '스마트에너지' in match_clean or
                '지속가능에너지' in match_clean or
                'TV채널' in match_clean or
                'TV방송' in match_clean or
                'AI협력' in match_clean or
                'AI학습' in match_clean or
                'LNG선' in match_clean or
                'KAL기' in match_clean or
                'CNN이' in match_clean or
                'CNN방송' in match_clean or
                '디스플레이' in match_clean
            )
            if not is_excluded and len(match_clean) >= 3:
                companies.add(match_clean)
        
        # 패턴 3: 한글 기업명 + 특정 업종 (제약, 타이어, 글로벌, 플레이 등 포함)
        # 단, "차"로 끝나는 경우는 제외 목록 확인 (인종차, 참석차 등 제외)
        korean_company_pattern = r'[가-힣]+(?:중공업|항공우주|바이오|제약|화학|전자|건설|물산|에너지|석유|가스|전력|엔진|게임즈|시스템|타이어|글로벌|플레이|차|자동차)(?:\(주\)|\(유\))?'
        korean_matches = re.findall(korean_company_pattern, text)
        for match in korean_matches:
            match_clean = match.strip()
            # "자동차" 단독은 제외 (실제 기업명이 아님)
            if match_clean == '자동차':
                continue
            # "차"로 끝나는 경우 특별 처리
            if match_clean.endswith('차') and not match_clean.endswith('자동차'):
                # 제외 목록에 있는 "차" 단어 확인
                if match_clean in excluded_generic_terms:
                    continue
                # 일반적인 "XX차" 패턴 제외 (인종차, 참석차, 방문차 등)
                if len(match_clean) <= 4 and match_clean.endswith('차'):
                    # 허용 목록에 없는 경우 제외
                    if match_clean not in ['현대차', '기아차']:
                        continue
            # 제외 목록 확인
            is_excluded = (
                match_clean in excluded_generic_terms or
                match_clean == '자동차' or  # "자동차" 단독 제외
                any(excluded == match_clean for excluded in excluded_generic_terms) or
                any(excluded in match_clean for excluded in ['인종차', '참석차', '방문차', '출장차', '회의차'])
            )
            if not is_excluded and len(match_clean) >= 3:
                companies.add(match_clean)
        
        # 패턴 4: 특정 기업명 패턴 (제목에서 직접 추출)
        # 예: "KAI, 이집트..." 또는 "STX엔진, 이집트..." 같은 패턴
        direct_company_patterns = [
            # 특정 기업명 전체 패턴 (우선순위 높음)
            r'(?:대웅제약|한국타이어|넥센타이어|금호타이어|베스핀글로벌|퓨처플레이|현대차|현대자동차|현대건설|삼성물산|대우건설|GS건설)',
            # 기업명 + 업종 조합
            r'\b(KAI|STX|LG|SK|GS|CJ|현대|삼성|롯데|한화|두산|포스코|넥슨|넷마블|NC소프트|카카오|대웅|베스핀|퓨처|한국타이어|넥센타이어|금호타이어)(?:차|엔진|게임즈|시스템|테크|소프트|바이오|제약|화학|전자|건설|물산|에너지|석유|가스|전력|중공업|항공우주|글로벌|플레이|자동차)?\b',
            # 일반 한글 기업명 + 업종
            r'[가-힣]+(?:게임즈|엔진|시스템|테크|소프트|바이오|제약|화학|전자|건설|물산|에너지|석유|가스|전력|중공업|항공우주|타이어|글로벌|플레이|차|자동차)(?:\(주\)|\(유\))?',
        ]
        
        for pattern in direct_company_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                if isinstance(match, tuple):
                    match_clean = ''.join(match).strip()
                else:
                    match_clean = match.strip()
                # 제외 목록 확인
                is_excluded = (
                    any(excluded.lower() in match_clean.lower() for excluded in excluded_generic_terms) or
                    match_clean in excluded_generic_terms or
                    match_clean in excluded_abbreviations
                )
                if not is_excluded and len(match_clean) >= 2:
                    companies.add(match_clean)
        
        # 최종 필터링: 너무 짧거나 일반적인 단어 제거
        filtered_companies = []
        for company in companies:
            company_clean = company.strip()
            
            # 조사 제거 (AI가 -> AI, AI를 -> AI 등)
            for particle in ['가', '를', '은', '는', '의', '와', '과', '로', '으로', '에', '에서', '도', '만', '까지', '부터']:
                if company_clean.endswith(particle) and len(company_clean) > len(particle):
                    company_clean = company_clean[:-len(particle)]
            
            # 최소 길이 확인
            if len(company_clean) < 2:
                continue
            # 제외 약어 확인 (엄격하게 - 정확히 일치)
            if company_clean.upper() in excluded_abbreviations:
                continue
            # 제외 조사기업/통신사 확인 (엄격하게)
            if company_clean in excluded_companies or company_clean.upper() in [e.upper() for e in excluded_companies]:
                continue
            # 제외 단어 확인 (정확히 일치하거나 포함)
            if company_clean in excluded_generic_terms:
                continue
            if any(excluded == company_clean for excluded in excluded_generic_terms):
                continue
            # 제외 단어가 포함된 경우 확인
            if any(excluded in company_clean for excluded in excluded_generic_terms):
                # "자동차" 단독은 제외
                if company_clean == '자동차':
                    continue
                # 단, 실제 기업명에 포함될 수 있는 경우는 예외 (예: "현대자동차"는 허용)
                if not any(allowed in company_clean for allowed in ['현대자동차', '기아자동차', '현대차', '기아차']):
                    continue
            # "XX기업", "XX회사" 같은 일반적인 패턴 제외 (단, 특정 기업명은 포함)
            if company_clean.endswith('기업') and len(company_clean) <= 5:
                continue
            if company_clean.endswith('회사') and len(company_clean) <= 4:
                continue
            # 영문 약어는 대부분 기구/단체 약자이므로 매우 제한적으로 처리
            # 모든 영문 약어(2자 이상)는 허용 목록에 없으면 모두 제외
            if re.match(r'^[A-Z]{2,}$', company_clean):
                if company_clean.upper() in excluded_abbreviations:
                    continue
                # 허용 목록에 명시적으로 있는 경우만 포함
                if company_clean.upper() not in allowed_company_abbreviations:
                    continue
            # "차"로 끝나는 일반 단어 제외
            if company_clean.endswith('차') and not company_clean.endswith('자동차'):
                if company_clean in ['인종차', '참석차', '방문차', '출장차', '회의차', '절차', '수차']:
                    continue
                if len(company_clean) <= 4 and company_clean not in ['현대차', '기아차']:
                    continue
            # "핀테크", "WRC" 같은 일반 단어 제외
            if company_clean in ['핀테크', 'WRC', 'FIFA', 'UEFA', 'NBA', 'NFL', 'MLB', 'KBO', 'EPL', 'SNS', 'AFP', 'MENA', 'PKK', 'NMC', 'ICT', 'WSJ']:
                continue
            # 추가 제외 패턴 확인
            excluded_patterns = [
                '뉴시스', '소화기병원', '도메인네임시스템', '액화천연가스',
                '청정에너지', '기후에너지', '스마트에너지', '지속가능에너지',
                'TV채널', 'TV방송', 'AI협력', 'AI학습', 'LNG선', 'KAL기',
                'CNN이', 'CNN방송', '디스플레이', '표현하기조차', 'UN군',
                'ICA공동행사', '수전력'
            ]
            if any(pattern in company_clean for pattern in excluded_patterns):
                # 실제 기업명에 포함될 수 있는 경우는 예외
                if not any(allowed in company_clean for allowed in ['현대자동차', '기아자동차', '현대차', '기아차']):
                    continue
            # "자동차" 단독은 제외 (실제 기업명이 아님)
            if company_clean == '자동차':
                continue
            filtered_companies.append(company_clean)
        
        # 부분 매칭 제거: 긴 기업명이 있으면 짧은 부분 매칭 제거
        # 예: "대웅제약"이 있으면 "대웅" 제거, "베스핀글로벌"이 있으면 "베스핀" 제거
        final_companies = []
        filtered_companies_sorted = sorted(filtered_companies, key=len, reverse=True)
        
        # 우선순위 기업명이 텍스트에 있는지 확인 (보호 목록) - 무조건 포함
        priority_found = []
        for priority_company in priority_companies:
            if priority_company in text:
                priority_found.append(priority_company)
                # 우선순위 기업명은 무조건 최종 결과에 포함 (filtered_companies에 없어도)
                final_companies.append(priority_company)
        
        for company in filtered_companies_sorted:
            # 우선순위 기업명은 이미 추가했으므로 건너뛰기
            if company in priority_found:
                continue
                
            # 우선순위 기업명이 있으면 부분 매칭 제거
            is_substring = False
            for priority_company in priority_found:
                if company in priority_company:
                    is_substring = True
                    break
            
            # 다른 더 긴 기업명에 포함되어 있는지 확인
            if not is_substring:
                for other_company in filtered_companies_sorted:
                    if company != other_company and company in other_company and len(company) < len(other_company):
                        # 부분 매칭인 경우 제거
                        # 예: "대웅"은 "대웅제약"에 포함되므로 제거
                        # 예: "베스핀"은 "베스핀글로벌"에 포함되므로 제거
                        # 예: "퓨처"는 "퓨처플레이"에 포함되므로 제거
                        # 단, "현대"와 "현대차"는 둘 다 유효할 수 있으므로 길이 차이가 2 이하인 경우만 제거
                        if len(other_company) - len(company) >= 2:
                            is_substring = True
                            break
            
            if not is_substring:
                final_companies.append(company)
        
        return final_companies
    
    def extract_issues(self, title, content='', country=''):
        """
        뉴스 제목과 본문에서 실제 사회 이슈를 추출 (해당 국가 관련 이슈만)
        예: '이재명 대통령 이집트 방한', '시리아 휴전', '사우디 아람코 계약'
        """
        issues = []
        full_text = title + ' ' + content
        
        # 제외할 패턴 (관련 없는 이슈)
        excluded_patterns = [
            r'의\s+주요\s+이슈',
            r'중동\s+주요\s+이슈',
            r'당시\s+주요\s+이슈',
            r'대통령과\s+주요\s+이슈',
            r'연구와\s+주요\s+이슈',
            r'까닭\s+주요\s+이슈',
            r'공식적인\s+주요\s+이슈',
            r'주요\s+이슈\s+만',
            r'주요\s+이슈\s+는',
        ]
        
        # 국가명 목록 (현재 국가 포함)
        countries_list = ARAB_COUNTRIES + ['사우디', 'UAE', '아랍에미리트']
        
        # 패턴 1: 인물 + 행동 + 국가/지역
        # 예: "이재명 대통령 이집트 방한", "윤석열 대통령 사우디 방문"
        pattern1 = r'([가-힣]+(?:\s+[가-힣]+)?)\s+(?:대통령|총리|장관|외교장관|경제장관|에너지장관)\s+([가-힣]+|사우디|UAE|이집트|쿠웨이트|카타르|바레인|오만|예멘|시리아|이라크|레바논|요르단|알제리|튀니지|모로코|리비아|팔레스타인)\s+(?:방한|방문|회담|정상회담|외교|협력|협정)'
        matches1 = re.findall(pattern1, full_text)
        for match in matches1:
            if len(match) == 2:
                target_country = match[1]
                # 해당 국가와 관련된 경우만 추가
                if country and target_country in country:
                    issue = f"{match[0]} {target_country} 방문"
                    issues.append(issue)
                elif not country or target_country in countries_list:
                    issue = f"{match[0]} {target_country} 방문"
                    issues.append(issue)
        
        # 패턴 2: 국가/지역 + 주요 사건 (제목에서 직접 추출)
        # 예: "시리아 휴전", "이집트 경제협력", "사우디 투자협력"
        event_keywords = ['휴전', '정전', '평화협정', '경제협력', '투자협력', '에너지협력', 
                         '무역협정', '인프라개발', '도시개발', '항만건설', '공항건설', 
                         '정상회담', '외교협력', '안보협력', '기술협력', '문화교류',
                         '계약', '투자', '프로젝트', '건설', '개발', '협력', '협정']
        
        for country_name in countries_list:
            for keyword in event_keywords:
                # 국가명 + 키워드 패턴
                pattern = f'{country_name}.*?{keyword}|{keyword}.*?{country_name}'
                if re.search(pattern, full_text):
                    # 해당 국가와 관련된 경우만 추가
                    if country and country_name in country:
                        issue = f"{country_name} {keyword}"
                        if issue not in issues:
                            issues.append(issue)
                    elif not country:
                        issue = f"{country_name} {keyword}"
                        if issue not in issues:
                            issues.append(issue)
        
        # 패턴 3: 기업명 + 행동 + 국가/지역
        # 예: "사우디 아람코 계약", "현대건설 사우디 프로젝트", "삼성물산 UAE 계약"
        pattern3 = r'([가-힣A-Za-z\s]+(?:아람코|ADNOC|Qatar Energy|현대건설|삼성물산|대우건설|GS건설|SK|LG|현대|삼성))\s+([가-힣]+|사우디|UAE|이집트|쿠웨이트|카타르|바레인|오만|예멘|시리아|이라크|레바논|요르단|알제리|튀니지|모로코|리비아|팔레스타인)?\s*(?:계약|투자|프로젝트|건설|개발|협력|협정|진출|진입)'
        matches3 = re.findall(pattern3, full_text)
        for match in matches3:
            if isinstance(match, tuple):
                company = match[0].strip()
                target_country = match[1] if len(match) > 1 and match[1] else ''
                # 해당 국가와 관련된 경우만 추가
                if country and target_country and target_country in country:
                    issue = f"{company} {target_country} 계약"
                    issues.append(issue)
                elif not country or (target_country and target_country in countries_list):
                    if target_country:
                        issue = f"{company} {target_country} 계약"
                    else:
                        issue = f"{company} 계약"
                    issues.append(issue)
        
        # 패턴 4: 제목에서 핵심 이슈 추출 (해당 국가 관련)
        # 제목이 짧고 명확한 경우 그대로 사용
        if country and country in title:
            # 불필요한 단어 제거
            clean_title = re.sub(r'\[.*?\]|\(.*?\)', '', title)  # 대괄호, 괄호 제거
            clean_title = re.sub(r'\s+', ' ', clean_title).strip()
            # 제외 패턴 확인
            if not any(re.search(pattern, clean_title) for pattern in excluded_patterns):
                if 10 <= len(clean_title) <= 80:
                    issues.append(clean_title)
        elif not country:
            # 국가가 지정되지 않은 경우, 제목이 명확한 경우만
            if any(keyword in title for keyword in event_keywords):
                clean_title = re.sub(r'\[.*?\]|\(.*?\)', '', title)
                clean_title = re.sub(r'\s+', ' ', clean_title).strip()
                if not any(re.search(pattern, clean_title) for pattern in excluded_patterns):
                    if 10 <= len(clean_title) <= 80:
                        issues.append(clean_title)
        
        # 중복 제거 및 정리
        unique_issues = []
        seen = set()
        for issue in issues:
            issue_clean = issue.strip()
            # 제외 패턴 확인
            if issue_clean and not any(re.search(pattern, issue_clean) for pattern in excluded_patterns):
                # "주요 이슈"로 끝나는 경우 제외 (너무 일반적)
                if not issue_clean.endswith('주요 이슈') and issue_clean not in seen and len(issue_clean) >= 5:
                    unique_issues.append(issue_clean)
                    seen.add(issue_clean)
        
        return unique_issues
    
    def analyze_country_news(self, country):
        """특정 국가의 뉴스를 분석 (최근 1개월 내 뉴스만)"""
        country_file = os.path.join(self.data_dir, f"{country}_news.json")
        
        if not os.path.exists(country_file):
            return {
                'companies': [],
                'issues': [],
                'news_count': 0
            }
        
        with open(country_file, 'r', encoding='utf-8') as f:
            news_list = json.load(f)
        
        # 최근 1개월 내 뉴스만 필터링
        today = datetime.now()
        one_month_ago = today - timedelta(days=30)
        recent_news = []
        
        for news in news_list:
            date_str = news.get('date', '')
            try:
                news_date = datetime.strptime(date_str, '%Y-%m-%d')
                if news_date >= one_month_ago:
                    recent_news.append(news)
            except:
                # 날짜 파싱 실패 시 포함 (최신 뉴스일 가능성)
                recent_news.append(news)
        
        all_companies = []
        # 뉴스 제목을 직접 이슈로 사용 (날것의 뉴스 제목)
        news_titles = []  # 뉴스 제목과 링크 저장
        
        for news in recent_news:
            title = news.get('title', '')
            content = news.get('content', '')
            link = news.get('link', '')
            
            # 기업명 추출
            companies = self.extract_companies(title + ' ' + content)
            all_companies.extend(companies)
            
            # 뉴스 제목을 이슈로 사용 (해당 국가가 포함된 제목만)
            if country and country in title:
                # 제목 정리: 대괄호, 괄호 제거, 길이 제한
                clean_title = re.sub(r'\[.*?\]|\(.*?\)', '', title)
                clean_title = re.sub(r'\s+', ' ', clean_title).strip()
                # 너무 긴 제목은 요약 (최대 60자)
                if len(clean_title) > 60:
                    clean_title = clean_title[:57] + '...'
                if clean_title and len(clean_title) >= 10:
                    news_titles.append({
                        'title': clean_title,
                        'link': link,
                        'original_title': title
                    })
        
        # Top 5 추출
        company_counter = Counter(all_companies)
        
        top_companies = [{'name': name, 'count': count} 
                        for name, count in company_counter.most_common(5)]
        
        # 주요 사회 이슈: 뉴스 제목을 빈도순으로 정렬 (최대 5개)
        # 같은 제목이 여러 번 나오면 카운트 증가
        title_counter = Counter([item['title'] for item in news_titles])
        top_issues = []
        seen_titles = set()
        
        for title_text, count in title_counter.most_common(10):
            if title_text not in seen_titles and count >= 1:  # 최소 1회 이상
                # 해당 제목의 첫 번째 뉴스 링크 찾기
                first_news = next((item for item in news_titles if item['title'] == title_text), None)
                issue_data = {
                    'issue': title_text,
                    'count': count,
                    'link': ''  # 주요 사회 이슈에서는 링크 제거
                }
                top_issues.append(issue_data)
                seen_titles.add(title_text)
                if len(top_issues) >= 5:
                    break
        
        return {
            'companies': top_companies,
            'issues': top_issues,
            'news_count': len(recent_news),
            'news_list': recent_news[:20]  # 최근 20개 뉴스
        }
    
    def analyze_all_countries(self):
        """모든 국가 데이터 분석"""
        all_data_file = os.path.join(self.data_dir, "all_countries_news.json")
        
        if not os.path.exists(all_data_file):
            return {}
        
        with open(all_data_file, 'r', encoding='utf-8') as f:
            all_data = json.load(f)
        
        # 국가별 분석 결과
        country_results = {}
        for country in ARAB_COUNTRIES:
            country_results[country] = self.analyze_country_news(country)
        
        # 전체 통합 분석 (최근 1개월 내 뉴스만)
        all_companies = []
        # 뉴스 제목을 직접 이슈로 사용
        news_titles = []
        
        today = datetime.now()
        one_month_ago = today - timedelta(days=30)
        
        for country, news_list in all_data.items():
            for news in news_list:
                # 최근 1개월 내 뉴스만 필터링
                date_str = news.get('date', '')
                try:
                    news_date = datetime.strptime(date_str, '%Y-%m-%d')
                    if news_date < one_month_ago:
                        continue
                except:
                    pass  # 날짜 파싱 실패 시 포함
                
                title = news.get('title', '')
                content = news.get('content', '')
                link = news.get('link', '')
                
                all_companies.extend(self.extract_companies(title + ' ' + content))
                
                # 뉴스 제목을 이슈로 사용 (아랍 국가 관련 제목만)
                if any(country_name in title for country_name in ARAB_COUNTRIES + ['사우디', 'UAE', '아랍에미리트']):
                    # 제목 정리: 대괄호, 괄호 제거, 길이 제한
                    clean_title = re.sub(r'\[.*?\]|\(.*?\)', '', title)
                    clean_title = re.sub(r'\s+', ' ', clean_title).strip()
                    # 너무 긴 제목은 요약 (최대 60자)
                    if len(clean_title) > 60:
                        clean_title = clean_title[:57] + '...'
                    if clean_title and len(clean_title) >= 10:
                        news_titles.append({
                            'title': clean_title,
                            'link': link
                        })
        
        company_counter = Counter(all_companies)
        title_counter = Counter([item['title'] for item in news_titles])
        
        # 주요 사회 이슈: 뉴스 제목을 빈도순으로 정렬 (최대 5개, 링크 없음)
        top_issues = []
        seen_titles = set()
        
        for title_text, count in title_counter.most_common(10):
            if title_text not in seen_titles and count >= 1:
                issue_data = {
                    'issue': title_text,
                    'count': count,
                    'link': ''  # 전체 아랍권 주요 이슈에서도 링크 제거
                }
                top_issues.append(issue_data)
                seen_titles.add(title_text)
                if len(top_issues) >= 5:
                    break
        
        overall_results = {
            'companies': [{'name': name, 'count': count} 
                         for name, count in company_counter.most_common(5)],
            'issues': top_issues
        }
        
        # 주요 국가 이슈 추출 (뉴스 제목 요약 + 링크 포함)
        major_issues = {}
        for country in MAJOR_COUNTRIES:
            if country in country_results:
                # 해당 국가의 뉴스 목록에서 가장 많이 언급된 제목 찾기
                country_file = os.path.join(self.data_dir, f"{country}_news.json")
                if os.path.exists(country_file):
                    with open(country_file, 'r', encoding='utf-8') as f:
                        news_list = json.load(f)
                    
                    # 최근 1개월 내 뉴스만 필터링
                    today = datetime.now()
                    one_month_ago = today - timedelta(days=30)
                    recent_news = []
                    
                    for news in news_list:
                        date_str = news.get('date', '')
                        try:
                            news_date = datetime.strptime(date_str, '%Y-%m-%d')
                            if news_date >= one_month_ago:
                                recent_news.append(news)
                        except:
                            recent_news.append(news)
                    
                    # 해당 국가가 포함된 뉴스 제목만 추출
                    country_titles = []
                    for news in recent_news:
                        title = news.get('title', '')
                        link = news.get('link', '')
                        if country in title:
                            clean_title = re.sub(r'\[.*?\]|\(.*?\)', '', title)
                            clean_title = re.sub(r'\s+', ' ', clean_title).strip()
                            if len(clean_title) > 80:
                                clean_title = clean_title[:77] + '...'
                            if clean_title and len(clean_title) >= 10:
                                country_titles.append({
                                    'title': clean_title,
                                    'link': link,
                                    'original_title': title
                                })
                    
                    # 가장 많이 언급된 제목 찾기
                    if country_titles:
                        title_counter = Counter([item['title'] for item in country_titles])
                        most_common_title = title_counter.most_common(1)[0][0]
                        first_news = next((item for item in country_titles if item['title'] == most_common_title), None)
                        
                        major_issues[country] = {
                            'issue': most_common_title,
                            'count': title_counter[most_common_title],
                            'link': first_news.get('link', '') if first_news else '',
                            'description': f"{country}에서 가장 많이 언급된 뉴스"
                        }
                    else:
                        major_issues[country] = {
                            'issue': f'{country} 관련 최근 뉴스',
                            'count': 0,
                            'link': '',
                            'description': f"{country} 관련 최근 뉴스 분석 중"
                        }
                else:
                    major_issues[country] = {
                        'issue': f'{country} 관련 최근 뉴스',
                        'count': 0,
                        'link': '',
                        'description': f"{country} 관련 최근 뉴스 분석 중"
                    }
            else:
                major_issues[country] = {
                    'issue': f'{country} 관련 최근 뉴스',
                    'count': 0,
                    'link': '',
                    'description': f"{country} 관련 최근 뉴스 분석 중"
                }
        
        # 결과 저장
        results = {
            'country_results': country_results,
            'overall_results': overall_results,
            'major_issues': major_issues
        }
        
        results_file = os.path.join(self.data_dir, "analysis_results.json")
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        return results

if __name__ == "__main__":
    analyzer = NewsAnalyzer()
    results = analyzer.analyze_all_countries()
    print("분석 완료!")
