(function () {
  'use strict';

  /* 1. Interaktiver Aussichten-Höhenvergleich (Kapitel 3) */
  function initViewpointsApp() {
    var root = document.getElementById('jp26-vp-app');
    if (!root) return;

    var list = document.getElementById('jp26-vp-list');
    var items = Array.prototype.slice.call(list.querySelectorAll('.jp26-vp-item'));
    var modeRadios = root.querySelectorAll('input[name="jp26-mode"]');
    var regionSelect = document.getElementById('jp26-vp-region');
    var typeSelect = document.getElementById('jp26-vp-type');
    var sortSelect = document.getElementById('jp26-vp-sort');
    var searchInput = document.getElementById('jp26-vp-search');
    var resetBtn = document.getElementById('jp26-vp-reset');
    var countEl = document.getElementById('jp26-vp-count');
    var maxInfoEl = document.getElementById('jp26-vp-maxinfo');

    var dlg = document.getElementById('jp26-vp-dialog');
    var dlgTitle = document.getElementById('jp26-dlg-title');
    var dlgImg = document.getElementById('jp26-dlg-img');
    var dlgImgPlaceholder = document.getElementById('jp26-dlg-img-placeholder');
    var dlgMeta = document.getElementById('jp26-dlg-meta');
    var dlgNn = document.getElementById('jp26-dlg-nn');
    var dlgAgl = document.getElementById('jp26-dlg-agl');
    var dlgBase = document.getElementById('jp26-dlg-base');
    var dlgGps = document.getElementById('jp26-dlg-gps');
    var dlgNote = document.getElementById('jp26-dlg-note');
    var dlgLink = document.getElementById('jp26-dlg-link');
    var dlgClose = document.getElementById('jp26-dlg-close');

    function getSelectedMode() {
      for (var i = 0; i < modeRadios.length; i++) {
        if (modeRadios[i].checked) return modeRadios[i].value;
      }
      return 'combined';
    }

    function updateView() {
      var mode = getSelectedMode();
      var region = regionSelect ? regionSelect.value : 'all';
      var type = typeSelect ? typeSelect.value : 'all';
      var sortBy = sortSelect ? sortSelect.value : 'chronological';
      var query = (searchInput ? searchInput.value : '').trim().toLowerCase();

      var visible = [];
      items.forEach(function (item) {
        var r = item.getAttribute('data-region');
        var t = item.getAttribute('data-type');
        var text = (
          item.getAttribute('data-title') + ' ' +
          item.getAttribute('data-city') + ' ' +
          item.getAttribute('data-note')
        ).toLowerCase();

        var show = (region === 'all' || r === region) &&
                   (type === 'all' || t === type) &&
                   (!query || text.indexOf(query) !== -1);
        item.hidden = !show;
        if (show) visible.push(item);

        var rowCombined = item.querySelector('.jp26-bar-line--combined');
        var rowNn = item.querySelector('.jp26-bar-line--nn');
        var rowAgl = item.querySelector('.jp26-bar-line--agl');
        if (rowCombined && rowNn && rowAgl) {
          rowCombined.hidden = mode !== 'combined';
          rowNn.hidden = mode === 'agl';
          rowAgl.hidden = mode === 'nn';
        }
      });

      visible.sort(function (a, b) {
        if (sortBy === 'nn-desc') return Number(b.getAttribute('data-nn')) - Number(a.getAttribute('data-nn'));
        if (sortBy === 'agl-desc') return Number(b.getAttribute('data-agl')) - Number(a.getAttribute('data-agl'));
        if (sortBy === 'base-desc') {
          var baseA = Math.max(0, Number(a.getAttribute('data-nn')) - Number(a.getAttribute('data-agl')));
          var baseB = Math.max(0, Number(b.getAttribute('data-nn')) - Number(b.getAttribute('data-agl')));
          return baseB - baseA;
        }
        if (sortBy === 'name-asc') return a.getAttribute('data-title').localeCompare(b.getAttribute('data-title'), 'de');
        return Number(a.getAttribute('data-order')) - Number(b.getAttribute('data-order'));
      });

      visible.forEach(function (item) { list.appendChild(item); });

      if (countEl) {
        countEl.textContent = visible.length + ' von ' + items.length + ' Aussichten sichtbar';
      }
      if (maxInfoEl) {
        if (visible.length === 0) {
          maxInfoEl.textContent = 'Keine Treffer für diese Filterkombination.';
        } else {
          var topNn = visible.reduce(function (best, el) {
            return Number(el.getAttribute('data-nn')) > Number(best.getAttribute('data-nn')) ? el : best;
          }, visible[0]);
          var topAgl = visible.reduce(function (best, el) {
            return Number(el.getAttribute('data-agl')) > Number(best.getAttribute('data-agl')) ? el : best;
          }, visible[0]);
          maxInfoEl.textContent =
            'Peak ü. NN: ' + topNn.getAttribute('data-title') + ' (' + topNn.getAttribute('data-nn') + ' m) · ' +
            'Peak AGL: ' + topAgl.getAttribute('data-title') + ' (' + topAgl.getAttribute('data-agl') + ' m)';
        }
      }
    }

    function openDetailDialog(item) {
      if (!dlg || typeof dlg.showModal !== 'function') return;
      var nn = Number(item.getAttribute('data-nn'));
      var agl = Number(item.getAttribute('data-agl'));
      var base = Math.max(0, nn - agl);
      var gps = item.getAttribute('data-gps');
      var imgUrl = item.getAttribute('data-img');
      var slug = item.getAttribute('data-slug');

      dlgTitle.textContent = item.getAttribute('data-title');
      dlgMeta.textContent =
        item.getAttribute('data-date') + ' · ' +
        item.getAttribute('data-city') + ' · ' +
        item.getAttribute('data-type-label');
      if (imgUrl) {
        dlgImg.hidden = false;
        dlgImg.src = imgUrl;
        dlgImg.alt = item.getAttribute('data-img-alt') || item.getAttribute('data-title');
        if (dlgImgPlaceholder) dlgImgPlaceholder.hidden = true;
      } else {
        dlgImg.hidden = true;
        dlgImg.removeAttribute('src');
        dlgImg.alt = '';
        if (dlgImgPlaceholder) dlgImgPlaceholder.hidden = false;
      }
      dlgNn.textContent = item.getAttribute('data-nn-label') + ' [' + item.getAttribute('data-nn-src') + ']';
      dlgAgl.textContent = item.getAttribute('data-agl-label') + ' [' + item.getAttribute('data-agl-src') + ']';
      dlgBase.textContent = '~' + base + ' m ü. NN (Geländebasis)';
      dlgGps.textContent = gps && gps !== '0' ? gps + ' m (ellipsoidisches Smartphone-GPS)' : 'Keine Abweichung im Beitrag';
      dlgNote.textContent = item.getAttribute('data-note');
      dlgLink.href = item.getAttribute('data-post-url');
      dlgLink.textContent = slug ? 'Originalen Reisebericht öffnen →' : 'Zur integrierten Etappe in Kapitel 2 →';
      dlg.showModal();
    }

    modeRadios.forEach(function (r) { r.addEventListener('change', updateView); });
    if (regionSelect) regionSelect.addEventListener('change', updateView);
    if (typeSelect) typeSelect.addEventListener('change', updateView);
    if (sortSelect) sortSelect.addEventListener('change', updateView);
    if (searchInput) searchInput.addEventListener('input', updateView);

    if (resetBtn) {
      resetBtn.addEventListener('click', function () {
        if (modeRadios[0]) modeRadios[0].checked = true;
        if (regionSelect) regionSelect.value = 'all';
        if (typeSelect) typeSelect.value = 'all';
        if (sortSelect) sortSelect.value = 'chronological';
        if (searchInput) searchInput.value = '';
        updateView();
      });
    }

    root.addEventListener('click', function (e) {
      var btn = e.target.closest('.jp26-vp-detail-btn');
      if (!btn) return;
      var item = btn.closest('.jp26-vp-item');
      if (item) openDetailDialog(item);
    });

    if (dlgClose && dlg) {
      dlgClose.addEventListener('click', function () { dlg.close(); });
    }

    updateView();
  }

  /* 2. Interaktiver Routen- & Etappen-Explorer (Kapitel 2) */
  function initRouteApp() {
    var root = document.getElementById('jp26-route-app');
    if (!root) return;

    var nodes = root.querySelectorAll('.jp26-svg-node');
    var buttons = root.querySelectorAll('.jp26-region-btn');
    var cards = root.querySelectorAll('.jp26-stage-card');
    var statusEl = document.getElementById('jp26-route-status');

    function setRegion(regionId) {
      nodes.forEach(function (n) {
        var active = regionId === 'all' || n.getAttribute('data-region') === regionId;
        n.classList.toggle('is-active', active && regionId !== 'all');
        n.style.opacity = active ? '1' : '0.45';
      });
      buttons.forEach(function (b) {
        var isCurrent = b.getAttribute('data-region') === regionId;
        b.setAttribute('aria-pressed', isCurrent ? 'true' : 'false');
        b.classList.toggle('is-active', isCurrent);
      });

      var shown = 0;
      cards.forEach(function (c) {
        var match = regionId === 'all' || c.getAttribute('data-region') === regionId;
        c.hidden = !match;
        if (match) shown++;
      });

      if (statusEl) {
        statusEl.textContent = 'Angezeigte Etappen: ' + shown + ' / ' + cards.length;
      }
    }

    nodes.forEach(function (node) {
      node.addEventListener('click', function () { setRegion(node.getAttribute('data-region')); });
      node.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          setRegion(node.getAttribute('data-region'));
        }
      });
    });

    buttons.forEach(function (btn) {
      btn.addEventListener('click', function () { setRegion(btn.getAttribute('data-region')); });
    });

    setRegion('all');
  }

  document.addEventListener('DOMContentLoaded', function () {
    initViewpointsApp();
    initRouteApp();
  });
})();
