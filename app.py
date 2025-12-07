"""
Flask 메인 애플리케이션
python app.py로 실행
"""
from flask import Flask, render_template_string
import sys
import os

# backend 모듈 경로 추가
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

# 기존 API 라우트 import
from api import app

# /hw1 엔드포인트 추가
@app.route('/hw1')
def hw1():
    """hw1 페이지"""
    html_content = """
    <!DOCTYPE html>
    <html lang="ko">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>HW1 - Arab News Tracker</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                display: flex;
                justify-content: center;
                align-items: center;
                padding: 20px;
            }
            .container {
                background: white;
                border-radius: 20px;
                box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
                padding: 40px;
                max-width: 800px;
                width: 100%;
                text-align: center;
            }
            h1 {
                color: #333;
                font-size: 2.5em;
                margin-bottom: 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
            }
            .subtitle {
                color: #666;
                font-size: 1.2em;
                margin-bottom: 30px;
            }
            .info-box {
                background: #f8f9fa;
                border-radius: 10px;
                padding: 20px;
                margin: 20px 0;
                text-align: left;
            }
            .info-box h2 {
                color: #667eea;
                margin-bottom: 15px;
                font-size: 1.5em;
            }
            .info-box p {
                color: #555;
                line-height: 1.6;
                margin-bottom: 10px;
            }
            .link-button {
                display: inline-block;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 15px 30px;
                border-radius: 10px;
                text-decoration: none;
                font-size: 1.1em;
                font-weight: bold;
                margin-top: 20px;
                transition: transform 0.3s ease, box-shadow 0.3s ease;
            }
            .link-button:hover {
                transform: translateY(-2px);
                box-shadow: 0 10px 20px rgba(102, 126, 234, 0.4);
            }
            .features {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 20px;
                margin-top: 30px;
            }
            .feature {
                background: #f8f9fa;
                padding: 20px;
                border-radius: 10px;
                border-left: 4px solid #667eea;
            }
            .feature h3 {
                color: #667eea;
                margin-bottom: 10px;
            }
            .feature p {
                color: #666;
                font-size: 0.9em;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Arab News Tracker</h1>
            <p class="subtitle">아랍 뉴스 트래커 - HW1 페이지</p>
            
            <div class="info-box">
                <h2>프로젝트 소개</h2>
                <p>이 프로젝트는 17개 아랍 국가의 뉴스를 수집하고 분석하는 웹 애플리케이션입니다.</p>
                <p>네이버 뉴스 API를 활용하여 최근 1개월간의 뉴스를 수집하고, 각 국가별로 가장 많이 언급된 기업과 주요 사회 이슈를 분석합니다.</p>
            </div>
            
            <div class="features">
                <div class="feature">
                    <h3>17개 국가</h3>
                    <p>이집트, 사우디아라비아, 요르단, 이라크, 시리아, 레바논, 알제리, 튀니지, 카타르, 쿠웨이트, 바레인, 아랍에미리트, 오만, 예멘, 모로코, 리비아, 팔레스타인</p>
                </div>
                <div class="feature">
                    <h3>실시간 분석</h3>
                    <p>최근 1개월간의 뉴스를 실시간으로 수집하고 분석합니다.</p>
                </div>
                <div class="feature">
                    <h3>기업 & 이슈</h3>
                    <p>각 국가별로 가장 많이 언급된 기업 Top 5와 주요 사회 이슈를 제공합니다.</p>
                </div>
            </div>
            
            <a href="/" class="link-button">메인 페이지로 이동</a>
        </div>
    </body>
    </html>
    """
    return render_template_string(html_content)

if __name__ == '__main__':
    # .env 파일에서 환경 변수 로드 (python-dotenv 사용)
    from dotenv import load_dotenv
    load_dotenv()
    
    # Flask 앱 실행
    app.run(debug=True, host='127.0.0.1', port=5000)

