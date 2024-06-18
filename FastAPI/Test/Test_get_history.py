from fastapi.responses import HTMLResponse


def test_get_history():
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Chat History</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                background-color: #333;
                color: #ccc;
                margin: 0;
                padding: 0;
            }
            .container {
                padding: 20px;
            }
            .header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 20px;
            }
            .welcome {
                font-size: 1.5em;
            }
            .buttons, .theme-buttons {
                display: flex;
                gap: 10px;
            }
            .btn {
                padding: 10px 20px;
                cursor: pointer;
            }
            .history {
                margin-top: 20px;
            }
            ul {
                list-style-type: none;
                padding: 0;
            }
            li {
                padding: 10px 0;
                display: flex;
                flex-direction: column;
                align-items: flex-start;
            }
            li.ai {
                align-items: flex-start;
            }
            li.human {
                align-items: flex-end;
            }
            .type {
                font-weight: bold;
            }
            .content {
                margin-top: 5px;
            }
            .light {
                background-color: #fff;
                color: #000;
            }
            .dark {
                background-color: #333;
                color: #ccc;
            }
            .input-container {
                margin-bottom: 20px;
                display: flex;
                gap: 10px;
            }
            .input-container input {
                padding: 10px;
                flex: 1;
            }
        </style>
    </head>
    <body class="dark">
        <div class="container">
            <div class="header">
                <span class="welcome">Welcome, 전태훈</span>
                <div class="buttons">
                    <button class="btn" onclick="window.location.href='/chatbot'">Go to Chatbot</button>
                    <button class="btn" onclick="window.location.href='/logout'">Logout</button>
                </div>
                <div class="theme-buttons">
                    <button class="btn" onclick="setTheme('light')">밝게</button>
                    <button class="btn" onclick="setTheme('dark')">어둡게</button>
                </div>
            </div>
            <div class="input-container">
                <input type="text" id="userIdTime" placeholder="Enter session ID">
                <button class="btn" onclick="loadHistory()">Load History</button>
            </div>
            <div class="history">
                <ul id="history_list">
                </ul>
            </div>
        </div>
        <script>
            function setTheme(theme) {
                document.body.classList.remove('light', 'dark');
                document.body.classList.add(theme);
            }

            async function loadHistory() {
                const sessionId = document.getElementById('userIdTime').value;
                const response = await fetch('/get_history', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ userIdTime: userIdTime })
                });
                const history = await response.json();
                const historyList = document.getElementById('history_list');
                historyList.innerHTML = '';
                history.forEach(item => {
                    const listItem = document.createElement('li');
                    listItem.className = item.type;
                    listItem.innerHTML = `<div class='type'>${item.type}</div><div class='content'>${item.content}</div>`;
                    historyList.appendChild(listItem);
                });
            }
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)