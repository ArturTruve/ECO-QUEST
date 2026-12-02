'use strict';


let score=0;
let questionIsOpen=false;
let randomNumber=0;
let questionCount=0;
let playerName = '';

const pointsPerAnswer=5;

//Kysymykset
const question = [
    'Kysymys1',
    'Kysymys2',
    'Kysymys3',
    'Kysymys4',
    'Kysymys5',
];

//vastaukset
const answer =[
    'Vastaus1',
    'Vastaus2',
    'Vastaus3',
    'Vastaus4',
    'Vastaus5',
];

//Flaskin tarkistus ennen JSONIN tallentamista
function saveScore() {
    const data = {
        player:playerName,
        score: score
    };

    fetch('/api/leaderboard', {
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
    questionCount=0;
    questionIsOpen=false;

    document.querySelector('#score').innerText='Pisteet: 0';
    document.querySelector('#question').innerText='';
    document.querySelector('#result').innerText='';
    document.querySelector('#npcText').innerText='';

    //game-button
    document.querySelector('#npcButton').hidden = false;
    document.querySelector('#answer').hidden = false;
    document.querySelector('#send').hidden = false;
    document.querySelector('#result').hidden = false;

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

//NPC-Button
document.querySelector('#npcButton').addEventListener('click', function(){
    
    if(questionIsOpen===false && questionCount<5) {
        
        document.querySelector('#npcText').innerText='Hei! Haluatko vastata kysymyksen?'
        
        newQuestion();
    }
});

//Arvotaan uusi kysymys pelaajalle
function newQuestion() {
    randomNumber=Math.random()*question.length;

    //arpoo yhden kysymyksen viidestä ja muuttaa desimaaliluku kokonaisluvuksi
    if(randomNumber<1) {
        randomNumber=0; 
    }else if (randomNumber<2){
        randomNumber=1;
    } else if(randomNumber<3){
        randomNumber=2;
    }else if(randomNumber<4){
        randomNumber=3;
    }else{
        randomNumber=4;
    }

    document.querySelector('#question').innerText=question[randomNumber];
    
    document.querySelector('#answer').value='';
    
    document.querySelector('#result').innerText='';

    questionIsOpen=true;
}

//Katsotaan menikö kysymys oikein, jos ei niin meni väärin.
document.querySelector('#send').addEventListener('click', function() {
    if (questionIsOpen===false) {
        return;
    }
    const playerAnswer=document.querySelector('#answer').value;
    if(playerAnswer===answer[randomNumber]) {
        document.querySelector('#result').innerText='Vastasit oikein!';
        score=score+pointsPerAnswer; 
    }else{
        document.querySelector('#result').innerText='Vastasit väärin!';
    }
    questionCount=questionCount+1;

    document.querySelector('#score').innerHTML='Pisteet: ' + score;

    questionIsOpen=false;

    if(questionCount===5) {

        saveScore();

        document.querySelector('#npcText').innerText = 'Kiitos pelaamisesta!';

        document.querySelector('#question').innerText = '';

        document.querySelector('#result').innerText = 'Peli päättyi! Sait ' + score + ' pistettä!';

        // BUTTON-HIDDEN
        document.querySelector('#npcButton').hidden = true;
        document.querySelector('#answer').hidden = true;
        document.querySelector('#send').hidden = true;
    }
});

console.log('Peli alkaa!');
console.log('Pisteet:' + score);