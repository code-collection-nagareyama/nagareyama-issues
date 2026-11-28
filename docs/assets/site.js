
(function(){
  var grid = document.getElementById('grid');
  if(!grid) return;

  // 絞り込みは JS でしか動かない。JS が動かない環境では出さない。
  // 押しても何も起きないチップが15個並ぶのを避ける。
  var filters = document.getElementById('filters');
  if(filters) filters.hidden = false;

  var cards = Array.prototype.slice.call(grid.querySelectorAll('.card'));
  var count = document.getElementById('count');
  var empty = document.getElementById('empty');
  var emptyReset = document.getElementById('empty-reset');
  var themeBtns = Array.prototype.slice.call(document.querySelectorAll('.chip[data-theme]'));
  var allBtn = document.querySelector('.chip[data-all]');
  var sortBtns = Array.prototype.slice.call(document.querySelectorAll('.chip.sort'));
  var known = themeBtns.map(function(b){ return b.dataset.theme; });

  function idnum(c){
    var el = c.querySelector('.card-id');
    return el ? (parseInt(el.textContent.replace(/[^0-9]/g, ''), 10) || 0) : 0;
  }
  var KEYS = {
    id:   idnum,
    data: function(c){ return -parseInt(c.dataset.data, 10); },
    easy: function(c){ return parseInt(c.dataset.diff, 10); }
  };

  var active = new Set();
  var sort = 'id';
  var laidOut = null;

  function press(btn, on){
    if(!btn) return;
    btn.classList.toggle('on', on);
    btn.setAttribute('aria-pressed', on ? 'true' : 'false');
  }

  // いまの選択をもとに、チップの点灯状態を描き直す。
  // 「すべて」はテーマを選んでいないときに点灯する。押せば解除できることが、そこで分かる。
  function paint(){
    themeBtns.forEach(function(b){ press(b, active.has(b.dataset.theme)); });
    press(allBtn, active.size === 0);
    sortBtns.forEach(function(b){ press(b, b.dataset.sort === sort); });
  }

  function layout(){
    if(laidOut === sort) return;
    laidOut = sort;
    var key = KEYS[sort];
    var frag = document.createDocumentFragment();
    cards.slice().sort(function(a, b){
      var d = key(a) - key(b);
      return d !== 0 ? d : idnum(a) - idnum(b);
    }).forEach(function(c){ frag.appendChild(c); });
    grid.appendChild(frag);
  }

  function apply(){
    var shown = 0;
    cards.forEach(function(c){
      var ok = active.size === 0 || active.has(c.dataset.theme);
      c.hidden = !ok;
      if(ok) shown++;
    });
    if(count) count.textContent = shown;
    if(empty) empty.hidden = shown !== 0;
    layout();
  }

  function sync(){ paint(); apply(); }

  // 絞り込みと並び替えを URL に残す。共有したとき、再読み込みしたとき、
  // 詳細ページから戻ったときに復元できる。replaceState を使うので、
  // 戻るボタンを押してもチップ1つずつは戻らない。
  function toUrl(){
    var parts = [];
    if(active.size) parts.push('theme=' + encodeURIComponent(Array.from(active).join('|')));
    if(sort !== 'id') parts.push('sort=' + sort);
    var hash = parts.length ? '#' + parts.join('&') : '';
    if(hash === location.hash || (!hash && !location.hash)) return;
    try{ history.replaceState(null, '', location.pathname + location.search + hash); }
    catch(e){}
  }

  function fromUrl(){
    active.clear();
    sort = 'id';
    location.hash.replace(/^#/, '').split('&').forEach(function(kv){
      var i = kv.indexOf('=');
      if(i < 1) return;
      var k = kv.slice(0, i);
      var v = decodeURIComponent(kv.slice(i + 1));
      if(k === 'theme'){
        v.split('|').forEach(function(t){
          if(known.indexOf(t) !== -1) active.add(t);
        });
      }else if(k === 'sort' && KEYS[v]){
        sort = v;
      }
    });
  }

  themeBtns.forEach(function(b){
    b.addEventListener('click', function(){
      var t = b.dataset.theme;
      if(active.has(t)) active.delete(t); else active.add(t);
      sync();
      toUrl();
    });
  });

  if(allBtn){
    allBtn.addEventListener('click', function(){
      if(!active.size) return;
      active.clear();
      sync();
      toUrl();
    });
  }

  if(emptyReset){
    emptyReset.addEventListener('click', function(){
      active.clear();
      sync();
      toUrl();
      if(allBtn) allBtn.focus();
    });
  }

  sortBtns.forEach(function(b){
    b.addEventListener('click', function(){
      sort = b.dataset.sort;
      sync();
      toUrl();
    });
  });

  // 絞り込みを消さないよう、#main のようなページ内アンカーでは状態を読み直さない
  function isStateHash(){
    var h = location.hash.replace(/^#/, '');
    return h === '' || h.indexOf('=') !== -1;
  }
  function reread(){ if(isStateHash()){ fromUrl(); sync(); } }
  window.addEventListener('hashchange', reread);
  window.addEventListener('popstate', reread);

  fromUrl();
  sync();
})();
