"""
네이버 뉴스 검색 API를 사용한 크롤러
네이버 개발자 센터: https://developers.naver.com/
개선: 1개월치 뉴스를 날짜별로 골고루 수집 (관련도 순)
"""
import os
import json
import time
import requests
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
from urllib.parse import quote
from collections import Counter
from config import ARAB_COUNTRIES, DATA_DIR

class NaverAPICrawler:
    def __init__(self, client_id=None, client_secret=None):
        """
        네이버 API 크롤러 초기화
        
        Args:
            client_id: 네이버 개발자 센터에서 발급받은 Client ID
            client_secret: 네이버 개발자 센터에서 발급받은 Client Secret
        """
        self.api_url = "https://openapi.naver.com/v1/search/news.json"
        self.client_id = client_id or os.getenv('NAVER_CLIENT_ID', '')
        self.client_secret = client_secret or os.getenv('NAVER_CLIENT_SECRET', '')
        self.data_dir = DATA_DIR
        os.makedirs(self.data_dir, exist_ok=True)
        
        # requests 세션 설정
        self.session = requests.Session()
        self.session.headers.update({
            'X-Naver-Client-Id': self.client_id,
            'X-Naver-Client-Secret': self.client_secret,
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
        
        if not self.client_id or not self.client_secret:
            print("⚠️ 경고: 네이버 API 인증 정보가 없습니다.")
    
    def get_news_content(self, url):
        """
        네이버 뉴스 본문 가져오기
        참고: 본문 id는 newsct_article 또는 articleBodyContents
        """
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 본문 선택자 (여러 가지 시도)
            content_selectors = [
                '#newsct_article',  # 최신 네이버 뉴스 구조
                '#articleBodyContents',  # 기존 구조
                '#articleBody',
                '.article_body',
                '#newsEndContents',
                '.news_end_body'
            ]
            
            content = None
            for selector in content_selectors:
                content_elem = soup.select_one(selector)
                if content_elem:
                    # 스크립트, 스타일, iframe 제거
                    for script in content_elem(['script', 'style', 'iframe', 'a']):
                        script.decompose()
                    
                    content = content_elem.get_text(strip=True)
                    
                    # 불필요한 텍스트 제거
                    import re
                    content = re.sub(r'\[.*?\]', '', content)  # [기자명] 제거
                    content = re.sub(r'\(.*?\)', '', content)  # (사진=...) 제거
                    content = re.sub(r'\s+', ' ', content)  # 공백 정리
                    
                    if content and len(content) > 50:
                        return content
            
            return None
            
        except Exception as e:
            return None
    
    def search_news_pages(self, keyword, max_results=100, sort='sim', max_pages=20):
        """
        여러 페이지에 걸쳐 뉴스 수집 (날짜 분산을 위해 많은 페이지 수집)
        """
        news_list = []
        seen_links = set()
        display = 100  # 한 번에 최대 100개
        date_distribution = Counter()  # 날짜 분포 추적
        
        # "오만" 검색 시 검색어 수정 (국가명으로 명확히 검색)
        search_query = keyword
        if keyword == '오만':
            # "오만" 국가 관련만 검색하도록 쿼리 수정 (단순화)
            search_query = '오만 Oman'
        
        # 더 많은 페이지를 수집하여 날짜 분산
        for page in range(max_pages):
            if len(news_list) >= max_results:
                break
            
            start = page * display + 1
            
            try:
                params = {
                    'query': search_query,  # 수정된 검색어 사용
                    'display': min(display, max_results - len(news_list)),
                    'start': start,
                    'sort': sort  # 관련도 순
                }
                
                response = self.session.get(self.api_url, params=params, timeout=10)
                response.raise_for_status()
                
                data = response.json()
                
                if 'items' not in data:
                    break
                
                items = data['items']
                if not items:
                    break
                
                page_news = []
                for item in items:
                    # HTML 태그 제거
                    title = item.get('title', '').replace('<b>', '').replace('</b>', '').replace('&quot;', '"').replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
                    description = item.get('description', '').replace('<b>', '').replace('</b>', '').replace('&quot;', '"').replace('&amp;', '&')
                    link = item.get('link', '')
                    original_link = item.get('originallink', '')
                    pub_date = item.get('pubDate', '')
                    
                    # 날짜 파싱 (여러 형식 시도)
                    date_str = datetime.now().strftime('%Y-%m-%d')
                    if pub_date:
                        try:
                            # 네이버 API 날짜 형식: "Fri, 05 Dec 2025 10:05:00 +0900"
                            # 월 이름 매핑
                            month_map = {
                                'Jan': '01', 'Feb': '02', 'Mar': '03', 'Apr': '04',
                                'May': '05', 'Jun': '06', 'Jul': '07', 'Aug': '08',
                                'Sep': '09', 'Oct': '10', 'Nov': '11', 'Dec': '12'
                            }
                            
                            # 형식 1: "Fri, 05 Dec 2025 10:05:00 +0900"
                            parts = pub_date.split()
                            if len(parts) >= 4:
                                day = parts[1].zfill(2)
                                month = month_map.get(parts[2], '01')
                                year = parts[3]
                                date_str = f"{year}-{month}-{day}"
                            else:
                                # 형식 2: dateutil 사용 시도
                                try:
                                    from dateutil import parser
                                    dt = parser.parse(pub_date)
                                    date_str = dt.strftime('%Y-%m-%d')
                                except:
                                    # 형식 3: strptime 시도
                                    try:
                                        dt = datetime.strptime(pub_date.split('+')[0].strip(), '%a, %d %b %Y %H:%M:%S')
                                        date_str = dt.strftime('%Y-%m-%d')
                                    except:
                                        pass
                        except:
                            pass
                    
                    # news.naver.com 링크 우선 사용
                    final_link = link if 'news.naver.com' in link else original_link
                    
                    # 중복 제거
                    if final_link and final_link not in seen_links:
                        seen_links.add(final_link)
                        news_item = {
                            'title': title,
                            'link': final_link,
                            'original_link': original_link,
                            'naver_link': link if 'news.naver.com' in link else None,
                            'description': description,
                            'date': date_str,
                            'pub_date': pub_date,
                            'keyword': keyword,
                            'source': '네이버 뉴스'
                        }
                        page_news.append(news_item)
                        date_distribution[date_str] += 1
                
                news_list.extend(page_news)
                
                # 날짜 분포 확인
                unique_dates = len(date_distribution)
                if page % 5 == 0 and page > 0:
                    print(f"    페이지 {page+1}: {len(page_news)}개 수집, 날짜 분포: {unique_dates}일")
                
                time.sleep(0.1)  # API 호출 제한 고려
                
                if len(items) < display:
                    break
                    
            except requests.exceptions.HTTPError as e:
                if response.status_code == 401:
                    print(f"  오류: API 인증 실패")
                elif response.status_code == 429:
                    print(f"  오류: API 호출 제한 초과")
                    time.sleep(1)
                else:
                    print(f"  오류: {e}")
                break
            except Exception as e:
                print(f"  오류: {str(e)}")
                break
        
        return news_list, date_distribution
    
    def search_news(self, keyword, days=30, max_results=100, sort='sim'):
        """
        네이버 뉴스 검색 - 관련도 순과 날짜 순을 혼합하여 날짜 분산
        
        Args:
            keyword: 검색어
            days: 검색 기간 (일) - 참고용
            max_results: 최대 결과 수
            sort: 정렬 방식 ('sim': 관련도순, 'date': 날짜순) - 무시됨 (혼합 사용)
        
        Returns:
            뉴스 리스트
        """
        if not self.client_id or not self.client_secret:
            print(f"⚠️ API 인증 정보가 없어 {keyword} 검색을 건너뜁니다.")
            return []
        
        print(f"네이버 뉴스 API 검색 중: {keyword} (최근 {days}일, 날짜 분산)")
        
        # 전략: 관련도 순과 날짜 순을 혼합하여 수집
        # 1. 관련도 순으로 수집 (최신 뉴스 위주, 더 많은 페이지로 과거 뉴스 포함)
        # 2. 날짜 순으로 수집 (과거 뉴스 포함)
        # 3. 두 결과를 합쳐서 날짜별로 골고루 선택
        
        max_pages_sim = 30  # 관련도 순은 더 많은 페이지 수집 (과거 뉴스 포함)
        max_pages_date = 20  # 날짜 순은 적당히
        
        print(f"  1단계: 관련도 순으로 {max_pages_sim}페이지 수집 (과거 뉴스 포함)...")
        news_sim, date_dist_sim = self.search_news_pages(
            keyword, 
            max_results=max_results * 4,  # 더 많이 수집
            sort='sim',  # 관련도 순
            max_pages=max_pages_sim
        )
        print(f"    → {len(news_sim)}개 수집, 날짜 분포: {len(date_dist_sim)}일")
        
        print(f"  2단계: 날짜 순으로 {max_pages_date}페이지 수집...")
        news_date, date_dist_date = self.search_news_pages(
            keyword, 
            max_results=max_results * 3,
            sort='date',  # 날짜 순
            max_pages=max_pages_date
        )
        print(f"    → {len(news_date)}개 수집, 날짜 분포: {len(date_dist_date)}일")
        
        # 두 결과 합치기 (중복 제거 및 필터링)
        seen_links = set()
        combined_news = []
        
        # "오만" 검색 시 "오만하다" 관련 기사 제외 및 오만 국가 관련 기사만 포함
        is_oman_search = keyword == '오만'
        oman_exclude_keywords = ['오만하다', '오만한', '오만히', '오만스럽', '오만함', '오만해']
        oman_country_keywords = ['Oman', '오만 국가', '오만 정부', '오만 Sultan', '오만 왕국', '오만 정상회담', 
                                 '오만 방문', '오만 협력', '오만 투자', '오만 계약', '오만 건설', '오만 개발', 
                                 '오만 에너지', '오만 석유', '오만 가스', '오만산', '오만광물', '오만 두쿰',
                                 '오만 Muscat', '오만 수도', '오만 이브리', '오만 태양광', '오만 발전사업',
                                 '오만 BESS', '오만 신재생']
        
        for news in news_sim + news_date:
            link = news.get('link') or news.get('original_link', '')
            if link and link not in seen_links:
                # "오만" 검색 시 필터링
                if is_oman_search:
                    title = news.get('title', '').replace('<b>', '').replace('</b>', '')
                    description = news.get('description', '').replace('<b>', '').replace('</b>', '')
                    content_text = title + ' ' + description
                    
                    # 제목에 "오만하다" 관련 단어가 직접 포함된 경우 제외
                    title_has_exclude = any(exclude_word in title for exclude_word in oman_exclude_keywords)
                    if title_has_exclude:
                        continue
                    
                    # 오만 국가 관련 키워드 확인 (제목 또는 설명에 있어야 함)
                    has_oman_country_keyword = any(keyword in content_text for keyword in oman_country_keywords)
                    
                    # "오만" 또는 "Oman"이 포함되어 있는지 확인
                    has_oman_mention = '오만' in content_text or 'Oman' in content_text
                    
                    if not has_oman_mention:
                        # "오만"이나 "Oman"이 전혀 없는 경우 제외
                        continue
                    
                    # 국가 관련 키워드가 없으면 제외 (더 엄격한 필터링)
                    if not has_oman_country_keyword:
                        # 단, "오만"이 단독으로 명확히 국가명으로 사용된 경우만 포함
                        # (예: "오만과", "오만의", "오만에", "오만에서" 등)
                        oman_standalone_patterns = ['오만과', '오만의', '오만에', '오만에서', '오만으로', 
                                                   '오만을', '오만이', '오만은', '오만도', 
                                                   'Oman과', 'Oman의', 'Oman에', 'Oman에서', 'Oman으로',
                                                   'Oman을', 'Oman이', 'Oman은', 'Oman도']
                        if not any(pattern in content_text for pattern in oman_standalone_patterns):
                            continue
                
                seen_links.add(link)
                combined_news.append(news)
        
        print(f"  3단계: 합친 결과 {len(combined_news)}개, 날짜별로 골고루 선택...")
        
        # 날짜별로 그룹화
        news_by_date = {}
        for news in combined_news:
            date = news['date']
            if date not in news_by_date:
                news_by_date[date] = []
            news_by_date[date].append(news)
        
        # 날짜 분포 확인
        all_dates = sorted(news_by_date.keys(), reverse=True)
        print(f"    → 총 {len(all_dates)}일치 뉴스 발견")
        
        if len(all_dates) > 0:
            # 최근 30일 내 날짜만 필터링 (엄격하게)
            today = datetime.now()
            recent_dates = []
            for date_str in all_dates:
                try:
                    date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                    days_diff = (today - date_obj).days
                    # 정확히 30일 이내만 포함
                    if 0 <= days_diff <= days:
                        recent_dates.append(date_str)
                except:
                    pass
            
            # 최근 30일 내 뉴스가 없으면 빈 리스트 반환
            if not recent_dates:
                print(f"    ⚠️ 최근 {days}일 내 뉴스가 없습니다.")
                return []
            
            print(f"    → 최근 {days}일 내: {len(recent_dates)}일")
            
            # 날짜별로 골고루 분배 (날짜당 최대 개수 제한)
            selected_news = []
            selected_links = set()
            
            # 날짜당 최대 개수 계산 (균등 분배, 최신 날짜 집중 방지)
            # 예: 50개를 10일치에 분배하면 날짜당 5개
            # 하지만 최신 날짜에 집중되지 않도록 최대 6개로 제한
            base_per_date = max(1, max_results // len(recent_dates))
            max_per_date = min(base_per_date + 1, 6)  # 날짜당 최대 6개로 제한
            
            print(f"    날짜당 최대 {max_per_date}개씩 선택 (균등 분배)")
            
            # 각 날짜에서 최대 max_per_date개씩 선택
            for date in recent_dates:
                if len(selected_news) >= max_results:
                    break
                    
                date_news = news_by_date[date]
                count = 0
                
                for news in date_news:
                    if len(selected_news) >= max_results:
                        break
                    if count >= max_per_date:
                        break
                        
                    link = news.get('link') or news.get('original_link', '')
                    if link and link not in selected_links:
                        selected_news.append(news)
                        selected_links.add(link)
                        count += 1
            
            # 남은 슬롯이 있으면 날짜별로 순환하며 추가 (균등하게)
            if len(selected_news) < max_results:
                remaining = max_results - len(selected_news)
                date_idx = 0
                
                while remaining > 0 and date_idx < len(recent_dates) * 20:  # 최대 20바퀴
                    date = recent_dates[date_idx % len(recent_dates)]
                    date_news = news_by_date[date]
                    
                    for news in date_news:
                        link = news.get('link') or news.get('original_link', '')
                        if link and link not in selected_links:
                            selected_news.append(news)
                            selected_links.add(link)
                            remaining -= 1
                            if remaining <= 0:
                                break
                    
                    date_idx += 1
                    if remaining <= 0:
                        break
            
            # 남은 개수는 관련도 높은 순으로 채우기 (news_sim 우선)
            if len(selected_news) < max_results:
                remaining = max_results - len(selected_news)
                selected_links = {n.get('link') or n.get('original_link', '') for n in selected_news}
                
                # 관련도 순 뉴스 우선 추가
                for news in news_sim:
                    link = news.get('link') or news.get('original_link', '')
                    if link and link not in selected_links:
                        selected_news.append(news)
                        selected_links.add(link)
                        remaining -= 1
                        if remaining <= 0:
                            break
                
                # 그래도 부족하면 날짜 순 뉴스 추가
                if remaining > 0:
                    for news in news_date:
                        link = news.get('link') or news.get('original_link', '')
                        if link and link not in selected_links:
                            selected_news.append(news)
                            selected_links.add(link)
                            remaining -= 1
                            if remaining <= 0:
                                break
            
            news_list = selected_news[:max_results]
        else:
            news_list = combined_news[:max_results]
        
        # 날짜 분포 확인
        final_dates = Counter([n['date'] for n in news_list])
        print(f"  최종 선택: {len(news_list)}개, 날짜 분포: {len(final_dates)}일")
        if len(final_dates) > 0:
            top_dates = final_dates.most_common(10)
            print(f"  날짜별 분포:")
            for d in top_dates:
                print(f"    {d[0]}: {d[1]}개")
        
        # 본문 가져오기 (news.naver.com 링크만, 최대 20개)
        if news_list:
            print(f"  본문 수집 중... (news.naver.com 링크만, 최대 20개)")
            naver_news = [n for n in news_list if n.get('naver_link') or 'news.naver.com' in n.get('link', '')]
            
            for i, news in enumerate(naver_news[:20]):
                try:
                    target_link = news.get('naver_link') or news.get('link', '')
                    if 'news.naver.com' in target_link:
                        content = self.get_news_content(target_link)
                        if content:
                            news['content'] = content
                        time.sleep(0.2)  # 서버 부하 방지
                except:
                    pass
        
        print(f"{keyword}: 총 {len(news_list)}개 기사 수집 완료")
        return news_list
    
    def crawl_all_countries(self, max_results_per_country=100):
        """모든 아랍 국가에 대해 뉴스 크롤링"""
        if not self.client_id or not self.client_secret:
            print("\n⚠️ 네이버 API 인증 정보가 필요합니다.")
            return {}
        
        all_data = {}
        
        print(f"\n총 {len(ARAB_COUNTRIES)}개 국가 크롤링 시작...")
        print(f"각 국가당 최대 {max_results_per_country}개 기사 수집 (1개월치 골고루)\n")
        
        for idx, country in enumerate(ARAB_COUNTRIES, 1):
            print(f"\n[{idx}/{len(ARAB_COUNTRIES)}] === {country} 크롤링 시작 ===")
            news_list = self.search_news(country, days=30, max_results=max_results_per_country, sort='sim')
            all_data[country] = news_list
            
            # 각 국가별로 JSON 파일 저장
            country_file = os.path.join(self.data_dir, f"{country}_news.json")
            with open(country_file, 'w', encoding='utf-8') as f:
                json.dump(news_list, f, ensure_ascii=False, indent=2)
            
            print(f"{country}: {len(news_list)}개 기사 저장 완료")
            
            if idx < len(ARAB_COUNTRIES):
                time.sleep(0.5)  # API 호출 제한 고려
        
        # 전체 데이터 통합 저장
        all_data_file = os.path.join(self.data_dir, "all_countries_news.json")
        with open(all_data_file, 'w', encoding='utf-8') as f:
            json.dump(all_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n=== 크롤링 완료 ===")
        print(f"총 {sum(len(news) for news in all_data.values())}개 기사 수집")
        return all_data

if __name__ == "__main__":
    # 사용 방법:
    # 1. 환경 변수로 설정
    # export NAVER_CLIENT_ID='your_client_id'
    # export NAVER_CLIENT_SECRET='your_client_secret'
    
    # 2. 또는 직접 입력
    crawler = NaverAPICrawler(
        client_id='YOUR_CLIENT_ID',  # 여기에 입력
        client_secret='YOUR_CLIENT_SECRET'  # 여기에 입력
    )
    
    crawler.crawl_all_countries(max_results_per_country=100)
