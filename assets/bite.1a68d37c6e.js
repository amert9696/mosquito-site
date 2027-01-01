(() => {
  const game = document.querySelector('.bite-lab');
  if (!game) return;
  const labels = game.dataset, button = game.querySelector('button'), output = game.querySelector('output');
  const cursor = game.querySelector('i');
  const durations = [2100, 1730, 1420];
  let round = 0, hits = 0, animation, active = false;
  function finish(position) {
    if (!active) return;
    active = false;
    animation.pause();
    const good = position >= .65 && position <= .83;
    if (good) hits++;
    round++;
    output.textContent = (good ? labels.perfect : position < .65 ? labels.early : labels.late) + ' · ' + labels.score + ' ' + hits + ' / 3';
    button.textContent = round === 3 ? labels.again : labels.start + ' · ' + (round + 1) + '/3';
    game.classList.toggle('perfect',good);
  }
  function act() {
    if (active) return finish(animation.currentTime / durations[round]);
    if (round === 3) {round = 0; hits = 0;}
    animation?.cancel();
    game.classList.remove('perfect');
    active = true;
    output.textContent = labels.score + ' ' + hits + ' / 3';
    button.textContent = labels.bite + ' · ' + (round+1) + '/3';
    const a = animation = cursor.animate([{left:'0%'},{left:'100%'}],{duration:durations[round],fill:'forwards'});
    a.onfinish = () => {if(a===animation)finish(1)};
  }
  document.addEventListener('visibilitychange',()=>{ if(active)document.hidden?animation.pause():animation.play(); });
  button.addEventListener('click',act);
  document.addEventListener('keydown',e=>{
    if(e.code!=='Space'||!['BODY','BUTTON'].includes(e.target.tagName)||e.target.tagName==='BUTTON'&&e.target!==button)return;
    e.preventDefault();if(!e.repeat)act();
  });
  button.disabled=false;
})();
