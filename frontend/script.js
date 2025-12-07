// API 기본 URL
const API_BASE_URL = 'http://localhost:5000/api';

// 국가별 국기 이미지 매핑
const countryInfo = {
    '이집트': { image: 'images/flags/egypt.png' },
    '사우디아라비아': { image: 'images/flags/saudi_arabia.png' },
    '요르단': { image: 'images/flags/jordan.png' },
    '이라크': { image: 'images/flags/iraq.png' },
    '시리아': { image: 'images/flags/syria.png' },
    '레바논': { image: 'images/flags/lebanon.png' },
    '알제리': { image: 'images/flags/algeria.png' },
    '튀니지': { image: 'images/flags/tunisia.png' },
    '카타르': { image: 'images/flags/qatar.png' },
    '쿠웨이트': { image: 'images/flags/kuwait.png' },
    '바레인': { image: 'images/flags/bahrain.png' },
    '아랍에미리트': { image: 'images/flags/uae.png' },
    '오만': { image: 'images/flags/oman.png' },
    '예멘': { image: 'images/flags/yemen.png' },
    '모로코': { image: 'images/flags/morocco.png' },
    '리비아': { image: 'images/flags/libya.png' },
    '팔레스타인': { image: 'images/flags/palestine.png' }
};

// 초기화
document.addEventListener('DOMContentLoaded', async () => {
    // 로딩 페이지 표시
    showLoadingPage();
    
    // 자동으로 크롤링 시작
    await startAutoCrawling();
});

// 국가 목록 로드 및 표시
async function loadCountries() {
    try {
        const response = await fetch(`${API_BASE_URL}/countries`);
        const data = await response.json();
        
        const countriesGrid = document.getElementById('countriesGrid');
        countriesGrid.innerHTML = '';
        
        data.countries.forEach(country => {
            const countryButton = document.createElement('div');
            countryButton.className = 'country-button';
            countryButton.innerHTML = `
                <img src="${countryInfo[country]?.image || 'images/flags/default.png'}" alt="${country}" class="country-image">
                <div class="country-name">${country}</div>
            `;
            countryButton.addEventListener('click', () => openCountryModal(country));
            countriesGrid.appendChild(countryButton);
        });
    } catch (error) {
        console.error('국가 목록 로드 실패:', error);
        // 오류 시 기본 국가 목록 표시
        displayDefaultCountries();
    }
}

// 기본 국가 목록 표시 (API 실패 시)
function displayDefaultCountries() {
    const countries = Object.keys(countryInfo);
    const countriesGrid = document.getElementById('countriesGrid');
    countriesGrid.innerHTML = '';
    
    countries.forEach(country => {
        const countryButton = document.createElement('div');
        countryButton.className = 'country-button';
        countryButton.innerHTML = `
            <img src="${countryInfo[country]?.image || 'images/flags/default.png'}" alt="${country}" class="country-image">
            <div class="country-name">${country}</div>
        `;
        countryButton.addEventListener('click', () => openCountryModal(country));
        countriesGrid.appendChild(countryButton);
    });
}

// 국가별 상세 모달 열기
async function openCountryModal(country) {
    const modal = document.getElementById('countryModal');
    const countryName = document.getElementById('modalCountryName');
    const companiesDiv = document.getElementById('modalCompanies');
    const keywordsDiv = document.getElementById('modalKeywords');
    const newsDiv = document.getElementById('modalNews');
    
    countryName.textContent = `${country} 관련 뉴스 분석`;
    modal.style.display = 'block';
    
    // 로딩 표시
    companiesDiv.innerHTML = '<p>로딩 중...</p>';
    keywordsDiv.innerHTML = '<p>로딩 중...</p>';
    newsDiv.innerHTML = '<p>로딩 중...</p>';
    
    try {
        const response = await fetch(`${API_BASE_URL}/country/${encodeURIComponent(country)}`);
        const data = await response.json();
        
        // 기업 Top 5 표시
        if (data.companies && data.companies.length > 0) {
            companiesDiv.innerHTML = data.companies.map((item, index) => `
                <div class="top-item">
                    <div class="top-item-header">
                        <span class="top-item-name">${index + 1}. ${item.name}</span>
                        <span class="top-item-count">${item.count}회</span>
                    </div>
                </div>
            `).join('');
        } else {
            companiesDiv.innerHTML = '<p>데이터가 없습니다.</p>';
        }
        
        // 주요 사회 이슈 표시 (링크 없음 - 뉴스 제목 요약)
        const issues = data.issues || data.keywords || [];
        if (issues.length > 0) {
            keywordsDiv.innerHTML = issues.map((item, index) => {
                const issueText = item.issue || item.keyword;
                // 링크 없이 표시
                return `
                    <div class="top-item">
                        <div class="top-item-header">
                            <span class="top-item-name">${index + 1}. ${issueText}</span>
                            <span class="top-item-count">${item.count}회</span>
                        </div>
                    </div>
                `;
            }).join('');
        } else {
            keywordsDiv.innerHTML = '<p>데이터가 없습니다.</p>';
        }
        
        // 뉴스 목록 표시
        if (data.news_list && data.news_list.length > 0) {
            newsDiv.innerHTML = data.news_list.map(news => `
                <div class="news-item">
                    <a href="${news.link}" target="_blank">${news.title}</a>
                    <div class="news-item-date">${news.date || ''}</div>
                </div>
            `).join('');
        } else {
            newsDiv.innerHTML = '<p>뉴스 데이터가 없습니다.</p>';
        }
    } catch (error) {
        console.error('국가 데이터 로드 실패:', error);
        companiesDiv.innerHTML = '<p>데이터를 불러오는 중 오류가 발생했습니다.</p>';
        keywordsDiv.innerHTML = '<p>데이터를 불러오는 중 오류가 발생했습니다.</p>';
        newsDiv.innerHTML = '<p>데이터를 불러오는 중 오류가 발생했습니다.</p>';
    }
}

// 모달 닫기
document.getElementById('closeModal').addEventListener('click', () => {
    document.getElementById('countryModal').style.display = 'none';
});

window.addEventListener('click', (event) => {
    const modal = document.getElementById('countryModal');
    if (event.target === modal) {
        modal.style.display = 'none';
    }
});

// 전체 아랍권 데이터 로드
async function loadOverallData() {
    try {
        const response = await fetch(`${API_BASE_URL}/overall`);
        const data = await response.json();
        
        // 기업 Top 5
        const companiesDiv = document.getElementById('overallCompanies');
        if (data.companies && data.companies.length > 0) {
            companiesDiv.innerHTML = data.companies.map((item, index) => `
                <div class="top-item">
                    <div class="top-item-header">
                        <span class="top-item-name">${index + 1}. ${item.name}</span>
                        <span class="top-item-count">${item.count}회</span>
                    </div>
                </div>
            `).join('');
        }
        else {
            companiesDiv.innerHTML = '<p>데이터가 없습니다.</p>';
        }
        
        // 주요 사회 이슈 표시 (링크 없음 - 뉴스 제목 요약)
        const keywordsDiv = document.getElementById('overallKeywords');
        const issues = data.issues || data.keywords || [];
        if (issues.length > 0) {
            keywordsDiv.innerHTML = issues.map((item, index) => {
                const issueText = item.issue || item.keyword;
                // 링크 없이 표시
                return `
                    <div class="top-item">
                        <div class="top-item-header">
                            <span class="top-item-name">${index + 1}. ${issueText}</span>
                            <span class="top-item-count">${item.count}회</span>
                        </div>
                    </div>
                `;
            }).join('');
        } else {
            keywordsDiv.innerHTML = '<p>데이터가 없습니다.</p>';
        }
    } catch (error) {
        console.error('전체 데이터 로드 실패:', error);
    }
}

// 주요 국가 이슈 로드
async function loadMajorIssues() {
    try {
        const response = await fetch(`${API_BASE_URL}/major-issues`);
        const data = await response.json();
        
        const issuesDiv = document.getElementById('majorIssues');
        issuesDiv.innerHTML = '';
        
        const majorCountries = ['사우디아라비아', '아랍에미리트', '이집트'];
        
        majorCountries.forEach(country => {
            if (data[country]) {
                const issue = data[country];
                const issueCard = document.createElement('div');
                issueCard.className = 'issue-card';
                const issueLink = issue.link || '';
                if (issueLink) {
                    issueCard.innerHTML = `
                        <div class="issue-country"><img src="${countryInfo[country]?.image || 'images/flags/default.png'}" alt="${country}" class="issue-country-image"> ${country}</div>
                        <a href="${issueLink}" target="_blank" class="issue-title">${issue.issue}</a>
                        <div class="issue-description">${issue.description || '최근 가장 많이 언급된 이슈입니다.'}</div>
                    `;
                } else {
                    issueCard.innerHTML = `
                        <div class="issue-country"><img src="${countryInfo[country]?.image || 'images/flags/default.png'}" alt="${country}" class="issue-country-image"> ${country}</div>
                        <div class="issue-title">${issue.issue}</div>
                        <div class="issue-description">${issue.description || '최근 가장 많이 언급된 이슈입니다.'}</div>
                    `;
                }
                issuesDiv.appendChild(issueCard);
            } else {
                // 데이터가 없어도 카드 표시
                const issueCard = document.createElement('div');
                issueCard.className = 'issue-card';
                issueCard.innerHTML = `
                    <div class="issue-country"><img src="${countryInfo[country]?.image || 'images/flags/default.png'}" alt="${country}" class="issue-country-image"> ${country}</div>
                    <div class="issue-title">데이터 수집 중</div>
                    <div class="issue-description">뉴스 데이터를 분석 중입니다.</div>
                `;
                issuesDiv.appendChild(issueCard);
            }
        });
    } catch (error) {
        console.error('주요 이슈 로드 실패:', error);
    }
}

// 크롤링 컨트롤 설정
function setupCrawlingControls() {
    const startBtn = document.getElementById('startCrawlingBtn');
    const stopBtn = document.getElementById('stopCrawlingBtn');
    const statusDiv = document.getElementById('crawlingStatus');
    
    startBtn.addEventListener('click', async () => {
        try {
            const response = await fetch(`${API_BASE_URL}/crawling/start`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    max_results: 30  // 각 국가당 30개
                })
            });
            
            const data = await response.json();
            
            if (response.ok) {
                startBtn.style.display = 'none';
                stopBtn.style.display = 'inline-block';
                statusDiv.style.display = 'block';
                
                // 크롤링 상태 확인 시작
                startStatusPolling();
            } else {
                alert('크롤링 시작 실패: ' + (data.error || '알 수 없는 오류'));
            }
        } catch (error) {
            console.error('크롤링 시작 오류:', error);
            alert('크롤링 시작 중 오류가 발생했습니다.');
        }
    });
    
    stopBtn.addEventListener('click', async () => {
        try {
            const response = await fetch(`${API_BASE_URL}/crawling/stop`, {
                method: 'POST'
            });
            
            const data = await response.json();
            if (response.ok) {
                alert('크롤링 중지 요청이 전송되었습니다.');
            }
        } catch (error) {
            console.error('크롤링 중지 오류:', error);
        }
    });
}

// 크롤링 상태 확인 (폴링)
let statusPollingInterval = null;

function startStatusPolling() {
    if (statusPollingInterval) {
        clearInterval(statusPollingInterval);
    }
    
    statusPollingInterval = setInterval(async () => {
        try {
            const response = await fetch(`${API_BASE_URL}/crawling/status`);
            const status = await response.json();
            
            updateCrawlingStatus(status);
            
            // 크롤링이 완료되면 폴링 중지 및 데이터 새로고침
            if (!status.is_running && status.progress === 100) {
                clearInterval(statusPollingInterval);
                statusPollingInterval = null;
                
                // 데이터 새로고침
                await loadOverallData();
                await loadMajorIssues();
                
                // 크롤링 완료 메시지
                setTimeout(() => {
                    alert('크롤링이 완료되었습니다! 데이터가 업데이트되었습니다.');
                }, 1000);
            }
        } catch (error) {
            console.error('상태 확인 오류:', error);
        }
    }, 2000);  // 2초마다 확인
}

function updateCrawlingStatus(status) {
    const messageEl = document.getElementById('statusMessage');
    const progressFill = document.getElementById('progressFill');
    const detailsEl = document.getElementById('statusDetails');
    const startBtn = document.getElementById('startCrawlingBtn');
    const stopBtn = document.getElementById('stopCrawlingBtn');
    
    messageEl.textContent = status.message || '크롤링 중...';
    progressFill.style.width = `${status.progress}%`;
    progressFill.textContent = `${status.progress}%`;
    
    if (status.current_country) {
        detailsEl.innerHTML = `
            <div>현재 국가: ${status.current_country}</div>
            <div>진행: ${status.current_index} / ${status.total_countries}</div>
            <div>수집된 기사: ${status.collected_news}개</div>
        `;
    }
    
    // 크롤링이 완료되면 버튼 상태 변경
    if (!status.is_running) {
        startBtn.style.display = 'inline-block';
        stopBtn.style.display = 'none';
    }
}

function checkCrawlingStatus() {
    // 페이지 로드 시 크롤링 상태 확인
    fetch(`${API_BASE_URL}/crawling/status`)
        .then(response => response.json())
        .then(status => {
            if (status.is_running) {
                // 크롤링이 진행 중이면 UI 업데이트
                document.getElementById('startCrawlingBtn').style.display = 'none';
                document.getElementById('stopCrawlingBtn').style.display = 'inline-block';
                document.getElementById('crawlingStatus').style.display = 'block';
                startStatusPolling();
            }
        })
        .catch(error => {
            console.error('상태 확인 오류:', error);
        });
}

// 로딩 페이지 표시
function showLoadingPage() {
    const loadingPage = document.getElementById('loadingPage');
    const mainContent = document.getElementById('mainContent');
    
    if (loadingPage) {
        loadingPage.style.display = 'flex';
    }
    if (mainContent) {
        mainContent.style.display = 'none';
    }
}

// 로딩 페이지 숨기기
function hideLoadingPage() {
    const loadingPage = document.getElementById('loadingPage');
    const mainContent = document.getElementById('mainContent');
    
    if (loadingPage) {
        loadingPage.classList.add('hidden');
        setTimeout(() => {
            loadingPage.style.display = 'none';
            if (mainContent) {
                mainContent.style.display = 'block';
            }
        }, 500);
    }
}

// 로딩 진행 상황 업데이트
function updateLoadingStatus(status) {
    const messageEl = document.getElementById('loadingMessage');
    const progressFill = document.getElementById('loadingProgressFill');
    const progressText = document.getElementById('loadingProgressText');
    const detailsEl = document.getElementById('loadingDetails');
    
    if (messageEl) {
        if (status.current_country) {
            messageEl.textContent = `${status.current_country} 뉴스 수집 중...`;
        } else {
            messageEl.textContent = status.message || '아랍권의 뉴스를 가져오고 있는 중입니다...';
        }
    }
    
    if (progressFill) {
        progressFill.style.width = `${status.progress}%`;
    }
    
    if (progressText) {
        progressText.textContent = `${status.progress}%`;
    }
    
    if (detailsEl && status.current_country) {
        detailsEl.innerHTML = `
            <div>현재 국가: ${status.current_country}</div>
            <div>진행: ${status.current_index} / ${status.total_countries}</div>
            <div>수집된 기사: ${status.collected_news}개</div>
        `;
    }
}

// 자동 크롤링 시작
async function startAutoCrawling() {
    try {
        // 먼저 크롤링 시작
        const response = await fetch(`${API_BASE_URL}/crawling/start`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                max_results: 100  // 각 국가당 100개 (1개월치 골고루)
            })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || '크롤링 시작 실패');
        }
        
        // 크롤링 상태 폴링 시작
        const statusInterval = setInterval(async () => {
            try {
                const statusResponse = await fetch(`${API_BASE_URL}/crawling/status`);
                const status = await statusResponse.json();
                
                updateLoadingStatus(status);
                
                // 크롤링 완료 시
                if (!status.is_running && status.progress === 100) {
                    clearInterval(statusInterval);
                    
                    // 데이터 로드
                    await loadCountries();
                    await loadOverallData();
                    await loadMajorIssues();
                    
                    // 로딩 페이지 숨기기
                    setTimeout(() => {
                        hideLoadingPage();
                    }, 1000);
                }
            } catch (error) {
                console.error('상태 확인 오류:', error);
            }
        }, 2000);  // 2초마다 확인
        
    } catch (error) {
        console.error('자동 크롤링 시작 오류:', error);
        const messageEl = document.getElementById('loadingMessage');
        if (messageEl) {
            messageEl.textContent = '오류가 발생했습니다. 페이지를 새로고침해주세요.';
        }
        
        // 오류 발생 시에도 기본 데이터 로드
        setTimeout(async () => {
            await loadCountries();
            await loadOverallData();
            await loadMajorIssues();
            hideLoadingPage();
        }, 2000);
    }
}

