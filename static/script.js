'use strict';


let score=0;
let questionIsOpen=false;
let currentStep = 0;
let randomNumber=0;
let questionCount=0;
let playerName = '';

const totalQuestionsToPlay = 5;

//Flaskin tarkistus ennen JSONIN tallentamista
async function saveScore() {
    const data = {
        player:playerName,
        score: score
    };

    await fetch('/api/leaderboard', {
        method:'POST',
        headers: {
            'Content-Type':'application/json'
        },
        body:JSON.stringify(data)
    });
}

//GAME-START
function startGame() {
    score = 0;
    currentStep = 0;
    questionCount = 0;
    questionIsOpen = false;

    document.querySelector('#score').innerText = 'Points: 0';
    document.querySelector('#question').innerText = '';
    document.querySelector('#result').innerText = '';
    document.querySelector('#npcText').innerText = 'Hello ' + playerName + '!';

    document.querySelector('#npcButton').hidden = false;
    document.querySelector('#answerSection').hidden = true;
    document.querySelector('#result').hidden = false;

    document.querySelectorAll('.option').forEach(function(btn) {
        btn.innerText = '';
        btn.disabled = true;
    });
}

//Play-button
document.querySelector('#playButton').addEventListener('click', function() {
    
    playerName=prompt('Pelaajan nimi:')

    if (playerName===null || playerName==='') {
        alert('Kirjoita pelaajan nimi')
        return;
    }

    document.querySelector('#menu').hidden=true
    document.querySelector('#gameScreen').hidden=false

    document.body.classList.add('game-bg');

    startGame();
});

document.querySelector('#restart').addEventListener('click', function() {
    startGame();
});

//"How to play" button

document.querySelector('#HowToPlay').addEventListener('click', function() {
    document.querySelector('#menu').hidden = true;
    document.querySelector('#howToPlayScreen').hidden = false;

    document.body.classList.add('how-bg');
});

//Back to menu
document.querySelector('#backToMenu').addEventListener('click', function() {
    document.querySelector('#howToPlayScreen').hidden = true;
    document.querySelector('#menu').hidden = false;

    document.body.classList.remove('how-bg');
});

document.querySelector('#backToMenuGs').addEventListener('click', function() {
    document.querySelector('#gameScreen').hidden = true;
    document.querySelector('#menu').hidden = false;

    document.body.classList.remove('game-bg');
});   


//NPC-Button
document.querySelector('#npcButton').addEventListener('click', function(){
    
    if(questionIsOpen===false && questionCount<totalQuestionsToPlay) {

        if(questionCount===0) {
            document.querySelector('#npcText').innerText='Hey, would you like to answer a question?';
        }
        document.querySelector('#answerSection').hidden = false;
        
        newQuestion();
    }
});

//Arvotaan uusi kysymys pelaajalle
async function newQuestion() {
    const response = await fetch(`/api/question/${currentStep}`);
    const data = await response.json();

    if (!response.ok) {
        document.querySelector('#result').innerText = data.error || 'Question could not be loaded.';
        return;
    }

    document.querySelector('#question').innerText = data.question;
    document.querySelector('#result').innerText = '';

    document.querySelectorAll('.option').forEach(function(button, index) {
        if (index < data.options.length) {
            button.innerText = data.options[index];
            button.hidden = false;
            button.disabled = false;
        } else {
            button.innerText = '';
            button.hidden = true;
            button.disabled = true;
        }
    });

    questionIsOpen = true;
}

document.querySelectorAll('.option').forEach(function(button) {
    button.addEventListener('click', async function() {
        if (questionIsOpen === false || button.disabled) {
            return;
        }

        questionIsOpen = false;
        document.querySelectorAll('.option').forEach(function(btn) {
            btn.disabled = true;
        });

        const choiceIndex = Number(button.dataset.index);

        const response = await fetch('/api/answer', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                step: currentStep,
                choice_index: choiceIndex
            })
        });

        const data = await response.json();
        if (!response.ok) {
            document.querySelector('#result').innerText = data.error || 'Vastauksen tarkistus epäonnistui.';
            return;
        }

        if (data.correct) {
            document.querySelector('#result').innerText = 'Your answer is correct!';
            score += data.points;
        } else {
            document.querySelector('#result').innerText = 'Your answer is inccorect!';
        }

        questionCount += 1;
        currentStep += 1;
        document.querySelector('#score').innerText = 'Points: ' + score;
        //Poistaa NPC:n tervehdys ensimmäisen vastauksen jälkeen
        document.querySelector('#npcText').innerText = '';

        if (questionCount === totalQuestionsToPlay) {
            await saveScore();

            document.querySelector('#npcText').innerText = 'Thanks for playing the game!';
            document.querySelector('#question').innerText = '';
            document.querySelector('#result').innerText = 'Game is over! You got ' + score + ' points!';

            document.querySelector('#npcButton').hidden = true;
            document.querySelector('#answerSection').hidden = true;
        }
    });
});


//LEADERBOARD-BUTTON

document.querySelector('#leaderboard').addEventListener('click', function() {
    document.querySelector('#menu').hidden=true;
    document.querySelector('#leaderboardScreen').hidden=false;

    document.body.classList.add('leaderboard-bg');
    loadLeaderboard();
});

//Back to menu

document.querySelector('#leaderboardBack').addEventListener('click', function(){
    document.querySelector('#leaderboardScreen').hidden=true;
    document.querySelector('#menu').hidden=false;

    document.body.classList.remove('leaderboard-bg');
});

//Haku leaderboard Flaskilta

function loadLeaderboard() {
    fetch('/api/leaderboard')
        .then(function(response) {
            return response.json();
        })
        .then(function(data) {
            const leaderboardBody = document.querySelector('#leaderboardBody');
            const leaderboardEmpty = document.querySelector('#leaderboardEmpty');

            // Taulukon tyhjennys
            leaderboardBody.innerHTML = '';

            if (data.entries.length === 0) {
                leaderboardEmpty.hidden = false;
                return;
            }

            leaderboardEmpty.hidden = true;
            
            //Dataa LEADERBORDIN
            data.entries.forEach(function(pelaaja, placenumber) {
                const row = document.createElement('tr');

                row.innerHTML = '<td>' + (placenumber + 1) + '</td>' +
                                '<td>' + pelaaja.player + '</td>' +
                                '<td>' + pelaaja.score + '</td>';

                leaderboardBody.appendChild(row);
            });
        });
}

console.log('Game start!');
console.log('Points:' + score);