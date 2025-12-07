"""
Flask API 서버 - 프론트엔드에 데이터 제공
크롤링 기능 포함
"""
from flask import Flask, jsonify, send_from_directory, request
from flask_cors import CORS
import os
import json
import threading
import time
from datetime import datetime
from analyzer import NewsAnalyzer
from naver_api_crawler import NaverAPICrawler
from config import ARAB_COUNTRIES, MAJOR_COUNTRIES, DATA_DIR

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

analyzer = NewsAnalyzer()

# 크롤링 상태 관리
crawling_status = {
    'is_running': False,
    'current_country': '',
    'current_index': 0,
    'total_countries': len(ARAB_COUNTRIES),
    'progress': 0,
    'message': '',
    'start_time': None,
    'collected_news': 0
}

@app.route('/')
def index():
    """메인 페이지"""
    return send_from_directory('../frontend', 'index.html')

@app.route('/styles.css')
def styles():
    """CSS 파일"""
    return send_from_directory('../frontend', 'styles.css')

@app.route('/script.js')
def script():
    """JavaScript 파일"""
    return send_from_directory('../frontend', 'script.js')

@app.route('/images/<path:filename>')
def images(filename):
    """이미지 파일"""
    return send_from_directory('../frontend/images', filename)

@app.route('/api/countries')
def get_countries():
    """아랍 17개국 목록 반환"""
    return jsonify({
        'countries': ARAB_COUNTRIES,
        'major_countries': MAJOR_COUNTRIES
    })

@app.route('/api/country/<country>')
def get_country_data(country):
    """특정 국가의 데이터 반환"""
    if country not in ARAB_COUNTRIES:
        return jsonify({'error': 'Invalid country'}), 400
    
    result = analyzer.analyze_country_news(country)
    # 키워드를 이슈로 변환 (하위 호환성)
    if 'keywords' in result:
        result['issues'] = result.pop('keywords')
    return jsonify(result)

@app.route('/api/overall')
def get_overall_data():
    """전체 아랍권 통합 데이터 반환"""
    results_file = os.path.join(DATA_DIR, "analysis_results.json")
    
    if os.path.exists(results_file):
        with open(results_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            overall = data.get('overall_results', {})
            # 키워드를 이슈로 변환 (하위 호환성)
            if 'keywords' in overall:
                overall['issues'] = overall.pop('keywords')
            return jsonify(overall)
    
    # 파일이 없으면 실시간 분석
    results = analyzer.analyze_all_countries()
    overall = results.get('overall_results', {})
    if 'keywords' in overall:
        overall['issues'] = overall.pop('keywords')
    return jsonify(overall)

@app.route('/api/major-issues')
def get_major_issues():
    """주요 국가 이슈 반환"""
    results_file = os.path.join(DATA_DIR, "analysis_results.json")
    
    if os.path.exists(results_file):
        with open(results_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return jsonify(data.get('major_issues', {}))
    
    # 파일이 없으면 실시간 분석
    results = analyzer.analyze_all_countries()
    return jsonify(results.get('major_issues', {}))

@app.route('/api/crawling/start', methods=['POST'])
def start_crawling():
    """크롤링 시작"""
    global crawling_status
    
    if crawling_status['is_running']:
        return jsonify({'error': '크롤링이 이미 실행 중입니다.'}), 400
    
    # 요청에서 설정 가져오기
    data = request.get_json() or {}
    max_results = data.get('max_results', 100)  # 기본값 100개 (1개월치 골고루)
    
    # 환경 변수 확인
    client_id = os.getenv('NAVER_CLIENT_ID')
    client_secret = os.getenv('NAVER_CLIENT_SECRET')
    
    if not client_id or not client_secret:
        return jsonify({
            'error': '네이버 API 인증 정보가 없습니다.',
            'message': '.env 파일에 NAVER_CLIENT_ID와 NAVER_CLIENT_SECRET을 설정해주세요. 자세한 내용은 README.md를 참고하세요.'
        }), 400
    
    # 크롤링 상태 초기화
    crawling_status = {
        'is_running': True,
        'current_country': '',
        'current_index': 0,
        'total_countries': len(ARAB_COUNTRIES),
        'progress': 0,
        'message': '크롤링 시작...',
        'start_time': datetime.now().isoformat(),
        'collected_news': 0
    }
    
    # 백그라운드에서 크롤링 시작
    thread = threading.Thread(
        target=run_crawling,
        args=(client_id, client_secret, max_results),
        daemon=True
    )
    thread.start()
    
    return jsonify({
        'status': 'started',
        'message': '크롤링이 시작되었습니다.'
    })

@app.route('/api/crawling/status')
def get_crawling_status():
    """크롤링 진행 상황 반환"""
    global crawling_status
    
    # 진행률 계산
    if crawling_status['total_countries'] > 0:
        progress = int((crawling_status['current_index'] / crawling_status['total_countries']) * 100)
        crawling_status['progress'] = progress
    
    return jsonify(crawling_status)

@app.route('/api/crawling/stop', methods=['POST'])
def stop_crawling():
    """크롤링 중지"""
    global crawling_status
    
    if not crawling_status['is_running']:
        return jsonify({'error': '실행 중인 크롤링이 없습니다.'}), 400
    
    crawling_status['is_running'] = False
    crawling_status['message'] = '크롤링 중지 요청됨...'
    
    return jsonify({
        'status': 'stopped',
        'message': '크롤링 중지 요청이 전송되었습니다.'
    })

def run_crawling(client_id, client_secret, max_results):
    """백그라운드에서 크롤링 실행"""
    global crawling_status
    
    try:
        crawler = NaverAPICrawler(client_id=client_id, client_secret=client_secret)
        all_data = {}
        
        for idx, country in enumerate(ARAB_COUNTRIES, 1):
            if not crawling_status['is_running']:
                crawling_status['message'] = '크롤링이 중지되었습니다.'
                break
            
            crawling_status['current_country'] = country
            crawling_status['current_index'] = idx
            crawling_status['message'] = f'{country} 뉴스 수집 중... ({idx}/{len(ARAB_COUNTRIES)})'
            
            # 크롤링 실행 (관련도 순으로 정렬하여 최신 뉴스 위주로 수집)
            news_list = crawler.search_news(country, days=30, max_results=max_results, sort='sim')
            all_data[country] = news_list
            
            # 각 국가별로 JSON 파일 저장
            country_file = os.path.join(DATA_DIR, f"{country}_news.json")
            with open(country_file, 'w', encoding='utf-8') as f:
                json.dump(news_list, f, ensure_ascii=False, indent=2)
            
            crawling_status['collected_news'] += len(news_list)
            crawling_status['message'] = f'{country} 완료: {len(news_list)}개 기사 수집'
            
            time.sleep(1)  # API 호출 제한 고려
        
        # 전체 데이터 통합 저장
        if crawling_status['is_running']:
            all_data_file = os.path.join(DATA_DIR, "all_countries_news.json")
            with open(all_data_file, 'w', encoding='utf-8') as f:
                json.dump(all_data, f, ensure_ascii=False, indent=2)
            
            # 데이터 분석
            crawling_status['message'] = '데이터 분석 중...'
            results = analyzer.analyze_all_countries()
            
            crawling_status['is_running'] = False
            crawling_status['message'] = f'완료! 총 {crawling_status["collected_news"]}개 기사 수집'
            crawling_status['progress'] = 100
            
    except Exception as e:
        crawling_status['is_running'] = False
        crawling_status['message'] = f'오류 발생: {str(e)}'

@app.route('/api/all-data')
def get_all_data():
    """모든 데이터 한 번에 반환"""
    results_file = os.path.join(DATA_DIR, "analysis_results.json")
    
    if os.path.exists(results_file):
        with open(results_file, 'r', encoding='utf-8') as f:
            return jsonify(json.load(f))
    
    # 파일이 없으면 실시간 분석
    results = analyzer.analyze_all_countries()
    return jsonify(results)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
