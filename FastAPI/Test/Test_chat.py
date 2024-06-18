from fastapi.responses import HTMLResponse


def test_get_chat():
    html_content = """
    <!DOCTYPE html>
    <html>
        <head>
            <title>Stream Example</title>
            <style>
                body {
                    display: flex;
                    flex-direction: column;
                    align-items: center;
                    margin: 0;
                    font-family: Arial, sans-serif;
                    padding-top: 20px;
                }
                #inputContainer {
                    display: flex;
                    width: 80%;
                    margin-bottom: 20px;
                }
                #questionInput {
                    flex: 1;
                    padding: 10px;
                    font-size: 16px;
                    border: 1px solid #ccc;
                    border-radius: 4px 0 0 4px;
                }
                #sendButton {
                    padding: 10px 20px;
                    font-size: 16px;
                    border: 1px solid #ccc;
                    border-left: 0;
                    border-radius: 0 4px 4px 0;
                    background-color: #4CAF50;
                    color: white;
                    cursor: pointer;
                }
                #sendButton:hover {
                    background-color: #45a049;
                }
                #stream {
                    width: 80%;
                    border: 1px solid #ccc;
                    padding: 10px;
                    border-radius: 4px;
                    background-color: #f9f9f9;
                    max-height: 60vh;
                    overflow-y: auto;
                }
            </style>
        </head>
        <body>
            <h1>Streaming Data</h1>
            <div id="inputContainer">
                <input type="text" id="questionInput" placeholder="Enter your question here">
                <button id="sendButton" onclick="fetchStream()">Send</button>
            </div>
            <div id="stream"></div>
            <script>
                document.getElementById('questionInput').addEventListener('keyup', function(event) {
                    if (event.key === 'Enter') {
                        fetchStream();
                    }
                });

                async function fetchStream() {
                    const question = document.getElementById('questionInput').value;
                    const session_id = "test_chat"; // session_id를 고정된 값으로 사용
                    const url = "/test_ask";
                    
                    // Clear previous content
                    const streamElement = document.getElementById('stream');
                    streamElement.innerHTML = '';

                    const response = await fetch(url, {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        },
                        body: JSON.stringify({ message: question, sender: session_id })
                    });
                    
                    const reader = response.body.getReader();
                    const decoder = new TextDecoder();

                    while (true) {
                        const { done, value } = await reader.read();
                        if (done) {
                            break;
                        }
                        const text = decoder.decode(value, { stream: true });
                        streamElement.innerHTML += text.replace(/\\n/g, "<br>");
                    }
                }
            </script>
        </body>
    </html>
    """
    return HTMLResponse(content=html_content)