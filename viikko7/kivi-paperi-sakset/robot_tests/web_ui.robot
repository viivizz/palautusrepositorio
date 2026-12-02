*** Settings ***
Library           Collections
Library           Process
Library           RequestsLibrary
Suite Setup       Start Web Application
Suite Teardown    Stop Web Application
Test Teardown     End Current Game

*** Variables ***
${BASE_URL}       http://127.0.0.1:5059
${PROJECT_ROOT}   ${CURDIR}${/}..

*** Test Cases ***
Web Page Opens
    ${response}=    GET On Session    kps    /
    Should Be Equal As Integers    ${response.status_code}    200
    Should Contain    ${response.text}    <h1>Kivi, paperi, sakset</h1>
    Should Contain    ${response.text}    name="pelimuoto"

New Game Can Be Started
    ${response}=    Start Game    c
    Should Contain    ${response.text}    Parannettu tekoäly
    Should Contain    ${response.text}    Pelaaja 1
    Should Contain    ${response.text}    Tasapelit

Player Versus Player Updates Scoreboard
    Start Game    a
    ${response}=    Submit Moves    k    s
    Should Match Regexp    ${response.text}    (?s)<span class="score-label">Pelaaja 1</span>\\s*<strong>1</strong>
    Should Match Regexp    ${response.text}    (?s)<span class="score-label">Tasapelit</span>\\s*<strong>0</strong>

Player Versus Player Game Ends At Five Wins
    Start Game    a
    FOR    ${round}    IN RANGE    5
        ${response}=    Submit Moves    k    s
    END
    Should Contain    ${response.text}    Pelaaja 1 voitti viidellä voitolla!
    Should Not Contain    ${response.text}    action="/pelaa"

Standard AI Accepts Player Move And Updates Scoreboard
    Start Game    b
    ${response}=    Submit Moves    k
    Should Match Regexp    ${response.text}    (?s)<span class="score-label">Tietokone</span>\\s*<strong>1</strong>

Standard AI Game Ends At Five Wins
    Start Game    b
    FOR    ${move}    IN    s    k    p    s    k
        ${response}=    Submit Moves    ${move}
    END
    Should Contain    ${response.text}    Pelaaja 1 voitti viidellä voitolla!
    Should Not Contain    ${response.text}    action="/pelaa"

Improved AI Accepts Player Move And Updates Scoreboard
    Start Game    c
    ${response}=    Submit Moves    k
    Should Match Regexp    ${response.text}    (?s)<span class="score-label">Tasapelit</span>\\s*<strong>1</strong>

Improved AI Game Ends At Five Wins
    Start Game    c
    FOR    ${move}    IN    s    k    s    s    s    s    s
        ${response}=    Submit Moves    ${move}
    END
    Should Contain    ${response.text}    Pelaaja 1 voitti viidellä voitolla!
    Should Not Contain    ${response.text}    action="/pelaa"

New Game Button Resets Current Game
    Start Game    c
    Submit Moves    s
    Submit Moves    p
    ${page}=    GET On Session    kps    /
    Should Contain    ${page.text}    Aloita uusi peli
    ${form}=    Create Dictionary    pelimuoto=c
    ${response}=    POST On Session    kps    /uusi-peli    data=${form}
    Should Contain    ${response.text}    Parannettu tekoäly
    Should Not Contain    ${response.text}    Viimeisimmät kierrokset
    Should Match Regexp    ${response.text}    (?s)<span class="score-label">Pelaaja 1</span>\\s*<strong>0</strong>
    Should Match Regexp    ${response.text}    (?s)<span class="score-label">Tietokone</span>\\s*<strong>0</strong>

*** Keywords ***
Start Web Application
    ${server}=    Start Process
    ...    uv
    ...    run
    ...    --project
    ...    .
    ...    --directory
    ...    src
    ...    flask
    ...    --app
    ...    web
    ...    run
    ...    --no-reload
    ...    --host
    ...    127.0.0.1
    ...    --port
    ...    5059
    ...    cwd=${PROJECT_ROOT}
    ...    stdout=DEVNULL
    ...    stderr=STDOUT
    Set Suite Variable    ${WEB_SERVER}    ${server}
    Create Session    kps    ${BASE_URL}
    Wait Until Keyword Succeeds    20 s    1 s    Web Application Is Ready

Web Application Is Ready
    ${response}=    GET On Session    kps    /
    Should Be Equal As Integers    ${response.status_code}    200

Stop Web Application
    Terminate Process    ${WEB_SERVER}
    Wait For Process    ${WEB_SERVER}    timeout=10 s
    Delete All Sessions

End Current Game
    POST On Session    kps    /lopeta

Start Game
    [Arguments]    ${mode}
    ${form}=    Create Dictionary    pelimuoto=${mode}
    ${response}=    POST On Session    kps    /uusi-peli    data=${form}
    Should Be Equal As Integers    ${response.status_code}    200
    RETURN    ${response}

Submit Moves
    [Arguments]    ${first_move}    ${second_move}=${EMPTY}
    ${form}=    Create Dictionary    ekan_siirto=${first_move}
    IF    $second_move != ''
        Set To Dictionary    ${form}    tokan_siirto    ${second_move}
    END
    ${response}=    POST On Session    kps    /pelaa    data=${form}
    Should Be Equal As Integers    ${response.status_code}    200
    RETURN    ${response}
