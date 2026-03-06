// dropzone.js v8 — multi upload fix: FormData manual append

// ════════════════════════════════════════
// REGISTRY: fieldName → fileList[]
// Dipakai initFormSubmit untuk append langsung ke FormData
// bypass inputEl.files yang tidak reliable di semua browser
// ════════════════════════════════════════
var _multiRegistry = {};


// ════════════════════════════════════════
// DROPZONE SINGLE
// ════════════════════════════════════════
function initDropzone(dzEl) {
  if (dzEl.classList.contains('dropzone-multi')) return;

  const input   = dzEl.querySelector('input[type="file"]');
  const empty   = dzEl.querySelector('.dz-empty');
  const preview = dzEl.querySelector('.dz-preview');
  const prevImg = preview && preview.querySelector('img');
  const dzInfo  = preview && preview.querySelector('.dz-info');
  const btnRem  = preview && preview.querySelector('.btn-remove');
  const btnChg  = preview && preview.querySelector('.btn-change');
  const fieldEl = dzEl.closest('.field');
  const errEl   = fieldEl && fieldEl.querySelector('.field-error');

  if (!input || !empty || !preview) return;
  if (!btnRem || !btnChg) return;

  function fmt(b) { return b > 1048576 ? (b/1048576).toFixed(1)+' MB' : Math.round(b/1024)+' KB'; }

  function showPreview(file) {
    var reader = new FileReader();
    reader.onload = function(e) { if (prevImg) prevImg.src = e.target.result; };
    reader.readAsDataURL(file);
    if (dzInfo) dzInfo.textContent = file.name + '  •  ' + fmt(file.size);
    empty.style.display = 'none';
    preview.classList.add('show');
    dzEl.classList.add('filled');
    dzEl.classList.remove('error-border');
    if (errEl) { errEl.textContent = ''; errEl.classList.remove('show'); }
  }

  function clearPreview() {
    if (prevImg) prevImg.src = '';
    empty.style.display = 'flex';
    preview.classList.remove('show');
    dzEl.classList.remove('filled', 'error-border');
    input.value = '';
  }

  function validate(file) {
    var ok = ['image/jpeg','image/png','image/webp'];
    if (ok.indexOf(file.type) === -1) { showError('Format tidak didukung (JPG/PNG/WEBP)'); return false; }
    if (file.size > 10 * 1024 * 1024) { showError('File terlalu besar (maks 10 MB)'); return false; }
    return true;
  }

  function showError(msg) {
    dzEl.classList.add('error-border');
    if (errEl) { errEl.textContent = msg; errEl.classList.add('show'); }
    clearPreview();
  }

  input.addEventListener('change', function() {
    if (input.files[0] && validate(input.files[0])) showPreview(input.files[0]);
  });

  dzEl.addEventListener('dragover', function(e) { e.preventDefault(); dzEl.classList.add('dragover'); });
  dzEl.addEventListener('dragleave', function() { dzEl.classList.remove('dragover'); });
  dzEl.addEventListener('drop', function(e) {
    e.preventDefault();
    dzEl.classList.remove('dragover');
    var file = e.dataTransfer.files[0];
    if (file && validate(file)) {
      var dt = new DataTransfer(); dt.items.add(file); input.files = dt.files;
      showPreview(file);
    }
  });

  btnRem.addEventListener('click', function(e) { e.stopPropagation(); clearPreview(); });
  btnChg.addEventListener('click', function(e) { e.stopPropagation(); input.click(); });
}


// ════════════════════════════════════════
// DROPZONE MULTI
// ════════════════════════════════════════
function initDropzoneMulti(dzEl, gridEl, emptyEl, inputEl, badgeEl) {
  if (!dzEl || !gridEl || !emptyEl || !inputEl) return;

  var fileList = [];

  // Daftarkan ke registry — key = name attribute input
  _multiRegistry[inputEl.name] = fileList;

  function fmt(b) { return b > 1048576 ? (b/1048576).toFixed(1)+' MB' : Math.round(b/1024)+' KB'; }

  function updateBadge() {
    if (badgeEl) badgeEl.textContent = fileList.length + ' foto';
  }

  function renderGrid() {
    gridEl.innerHTML = '';
    if (fileList.length === 0) {
      emptyEl.style.display = 'flex';
      dzEl.classList.remove('filled');
      updateBadge();
      return;
    }
    emptyEl.style.display = 'none';
    dzEl.classList.add('filled');

    fileList.forEach(function(file, idx) {
      var item = document.createElement('div');
      item.className = 'dz-multi-item';

      var img = document.createElement('img');
      img.alt = file.name;
      var objUrl = URL.createObjectURL(file);
      img.src = objUrl;
      img.onload = function() { URL.revokeObjectURL(objUrl); };

      var overlay = document.createElement('div');
      overlay.className = 'dz-item-overlay';

      var name = document.createElement('span');
      name.className = 'dz-item-name';
      name.textContent = (idx+1) + '. ' + file.name.substring(0, 20) + (file.name.length > 20 ? '…' : '');

      var btnDel = document.createElement('button');
      btnDel.type = 'button';
      btnDel.className = 'btn-remove-item';
      btnDel.textContent = '✕ Hapus';
      btnDel.addEventListener('click', function(e) {
        e.stopPropagation();
        fileList.splice(idx, 1);
        renderGrid();
      });

      overlay.appendChild(name);
      overlay.appendChild(btnDel);
      item.appendChild(img);
      item.appendChild(overlay);
      gridEl.appendChild(item);
    });

    if (fileList.length < 20) {
      var addBtn = document.createElement('div');
      addBtn.className = 'dz-multi-add';
      addBtn.innerHTML = '<span class="add-icon">+</span><span>Tambah</span>';
      addBtn.addEventListener('click', function(e) { e.stopPropagation(); inputEl.click(); });
      gridEl.appendChild(addBtn);
    }
    updateBadge();
  }

  function addFiles(newFiles) {
    var ok = ['image/jpeg','image/png','image/webp'];
    Array.from(newFiles).forEach(function(file) {
      if (fileList.length >= 20) return;
      if (ok.indexOf(file.type) === -1) return;
      if (file.size > 10 * 1024 * 1024) return;
      var isDupe = fileList.some(function(f) { return f.name === file.name && f.size === file.size; });
      if (!isDupe) fileList.push(file);
    });
    renderGrid();
  }

  dzEl.addEventListener('click', function(e) {
    if (e.target.closest('.btn-remove-item') || e.target.closest('.dz-multi-add')) return;
    if (fileList.length === 0) inputEl.click();
  });

  inputEl.addEventListener('change', function() {
    if (inputEl.files && inputEl.files.length > 0) addFiles(inputEl.files);
    inputEl.value = '';
  });

  dzEl.addEventListener('dragover', function(e) { e.preventDefault(); dzEl.classList.add('dragover'); });
  dzEl.addEventListener('dragleave', function() { dzEl.classList.remove('dragover'); });
  dzEl.addEventListener('drop', function(e) {
    e.preventDefault();
    dzEl.classList.remove('dragover');
    addFiles(e.dataTransfer.files);
  });

  renderGrid();
}


// ════════════════════════════════════════
// TOGGLE TIPE (OT / T)
// ════════════════════════════════════════
function initTipeToggle() {
  var btnOT  = document.getElementById('btn-ot');
  var btnT   = document.getElementById('btn-t');
  var hidden = document.getElementById('tipe_hidden');
  var cardOri  = document.getElementById('card-originating');
  var fieldOri = document.getElementById('field-ori-group');

  function setTipe(val) {
    if (!hidden) return;
    hidden.value = val;
    var isOT = (val === 'OT');
    if (btnOT) btnOT.classList.toggle('active', isOT);
    if (btnT)  btnT.classList.toggle('active', !isOT);
    if (cardOri)  cardOri.style.display  = isOT ? '' : 'none';
    if (fieldOri) fieldOri.style.display = isOT ? '' : 'none';
    updateJudulDokumentasi();
  }

  if (btnOT) btnOT.addEventListener('click', function() { setTipe('OT'); });
  if (btnT)  btnT.addEventListener('click',  function() { setTipe('T');  });
  setTipe('OT');
}


// ════════════════════════════════════════
// UPDATE JUDUL DOKUMENTASI
// ════════════════════════════════════════
function updateJudulDokumentasi() {
  var namaT  = document.getElementById('nama_t');
  var namaO  = document.getElementById('nama_o');
  var judulT = document.getElementById('judul-termi');
  var judulO = document.getElementById('judul-ori');
  var tVal   = namaT ? namaT.value.trim() : '';
  var oVal   = namaO ? namaO.value.trim() : '';
  if (judulT) judulT.textContent = tVal ? 'Dokumentasi Termi (' + tVal + ')' : 'Dokumentasi Terminating';
  if (judulO) judulO.textContent = oVal ? 'Dokumentasi Ori (' + oVal + ')' : 'Dokumentasi Originating';
}

function initJudulDokumentasi() {
  var namaT = document.getElementById('nama_t');
  var namaO = document.getElementById('nama_o');
  if (namaT) namaT.addEventListener('input', updateJudulDokumentasi);
  if (namaO) namaO.addEventListener('input', updateJudulDokumentasi);
}


// ════════════════════════════════════════
// TOGGLE KATEGORI LAYANAN
// ════════════════════════════════════════
function initWakilToggle() {
  var chk    = document.getElementById('toggle-wakil');
  var fields = document.getElementById('wakil-fields');
  if (!chk || !fields) return;
  chk.addEventListener('change', function() {
    fields.style.display = chk.checked ? '' : 'none';
  });
}


function initKategoriToggle() {
  var select = document.getElementById('kategori_layanan');
  var secTdm = document.getElementById('hasil-cc-tdm');
  var secIp  = document.getElementById('hasil-cc-ip');
  var secDf  = document.getElementById('hasil-dark-fiber');

  function toggle(val) {
    if (secTdm) secTdm.style.display = val === 'CC_TDM'     ? '' : 'none';
    if (secIp)  secIp.style.display  = val === 'CC_IP'      ? '' : 'none';
    if (secDf)  secDf.style.display  = val === 'DARK_FIBER' ? '' : 'none';
  }

  if (select) {
    select.addEventListener('change', function() { toggle(select.value); });
    toggle(select.value);
  }
}


// ════════════════════════════════════════
// PROGRESS STEPS
// ════════════════════════════════════════
function initProgressSteps() {
  var steps = document.querySelectorAll('.step');
  var cards = document.querySelectorAll('.card');
  if (!steps.length || !cards.length) return;

  var observer = new IntersectionObserver(function(entries) {
    entries.forEach(function(entry) {
      if (entry.isIntersecting) {
        var idx = Array.from(cards).indexOf(entry.target);
        var stepNum = Math.min(idx + 1, steps.length);
        steps.forEach(function(s) {
          var n = parseInt(s.dataset.step);
          if (n < stepNum)      s.className = 'step done';
          else if (n === stepNum) s.className = 'step active';
          else                    s.className = 'step';
        });
      }
    });
  }, { threshold: 0.3 });

  cards.forEach(function(c) { observer.observe(c); });
}


// ════════════════════════════════════════
// FORM SUBMIT — append multi files manual
// ════════════════════════════════════════
function initProgressClickable() {
  var steps = document.querySelectorAll('.step[data-target]');
  var select = document.getElementById('kategori_layanan');

  steps.forEach(function(step) {
    step.style.cursor = 'pointer';
    step.addEventListener('click', function() {
      var targetId = step.getAttribute('data-target');

      // Step 4 (Hasil Test): scroll ke section visible sesuai layanan aktif
      if (targetId === 'card-hasil' && select) {
        var val = select.value;
        var sectionId = val === 'CC_TDM' ? 'hasil-cc-tdm'
                      : val === 'CC_IP'  ? 'hasil-cc-ip'
                      : 'hasil-dark-fiber';
        var sec = document.getElementById(sectionId);
        if (sec) {
          sec.scrollIntoView({ behavior: 'smooth', block: 'start' });
          return;
        }
      }

      var target = document.getElementById(targetId);
      if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  });
}


function initFormSubmit() {
  var form        = document.getElementById('mainForm');
  var btn         = document.getElementById('btnGenerate');
  var btnIcon     = document.getElementById('btn-icon');
  var btnText     = document.getElementById('btn-text');
  var banner      = document.getElementById('success-banner');
  var progressWrap = document.getElementById('progressWrap');

  if (!form || !btn) return;

  form.addEventListener('submit', async function(e) {
    e.preventDefault();

    btn.disabled = true;
    if (btnIcon) btnIcon.textContent = '⏳';
    if (btnText) btnText.textContent = 'Sedang membuat dokumen...';
    if (progressWrap) progressWrap.classList.add('show');
    if (banner) banner.classList.remove('show');

    try {
      // Buat FormData dari form (field teks + file single)
      var fd = new FormData(form);

      // Debug: log isi registry sebelum append
      console.log('[submit] _multiRegistry keys:', Object.keys(_multiRegistry));
      Object.keys(_multiRegistry).forEach(function(fieldName) {
        console.log('[submit]', fieldName, '→', _multiRegistry[fieldName].length, 'file(s)',
                    _multiRegistry[fieldName].map(function(f){ return f.name + '(' + f.size + 'b)'; }));
      });

      // Hapus entry kosong dari FormData lalu append ulang dari registry
      Object.keys(_multiRegistry).forEach(function(fieldName) {
        fd.delete(fieldName);
        var files = _multiRegistry[fieldName];
        files.forEach(function(file) {
          fd.append(fieldName, file, file.name);
        });
      });

      // Verifikasi hasil
      Object.keys(_multiRegistry).forEach(function(fieldName) {
        var entries = fd.getAll(fieldName);
        console.log('[submit] fd verify', fieldName, '→', entries.length, 'entry(s)');
      });

      var res = await fetch('/api/generate', { method: 'POST', body: fd });

      if (!res.ok) {
        var err = await res.json().catch(function() { return {}; });
        throw new Error(err.detail || 'Gagal generate dokumen.');
      }

      var blob = await res.blob();
      var no_pa = (fd.get('no_pa') || 'dokumen').replace(/[/\\]/g, '-');
      var url  = URL.createObjectURL(blob);
      var a    = document.createElement('a');
      a.href = url; a.download = 'BAI_BATC_' + no_pa + '.docx';
      document.body.appendChild(a); a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);

      if (banner) banner.classList.add('show');
      window.scrollTo({ top: 0, behavior: 'smooth' });

    } catch(err) {
      alert('❌ ' + err.message);
    } finally {
      btn.disabled = false;
      if (btnIcon) btnIcon.textContent = '🚀';
      if (btnText) btnText.textContent = 'Generate Dokumen DOCX';
      if (progressWrap) progressWrap.classList.remove('show');
    }
  });
}


// ════════════════════════════════════════
// INIT
// ════════════════════════════════════════
document.addEventListener('DOMContentLoaded', function() {

  document.querySelectorAll('.dropzone').forEach(function(el) {
    if (!el.classList.contains('dropzone-multi')) initDropzone(el);
  });

  // Init semua multi dropzone SEKARANG meski hidden
  // agar _multiRegistry selalu terisi sebelum submit
  function initMultiById(dzId, gridId, emptyId, inputId, badgeId) {
    var dz    = document.getElementById(dzId);
    var grid  = document.getElementById(gridId);
    var empty = document.getElementById(emptyId);
    var input = document.getElementById(inputId);
    var badge = badgeId ? document.getElementById(badgeId) : null;
    if (dz && grid && empty && input) {
      initDropzoneMulti(dz, grid, empty, input, badge);
    }
  }

  initMultiById('dz-asplan', 'asplan-grid', 'asplan-empty', 'input-asplan', 'badge-asplan');
  initMultiById('dz-otdr',   'otdr-grid',   'otdr-empty',   'input-otdr',   null);
  initMultiById('dz-bert',   'bert-grid',   'bert-empty',   'input-bert',   null);

  initWakilToggle();
  initProgressClickable();
  initTipeToggle();
  initJudulDokumentasi();
  initKategoriToggle();
  initProgressSteps();
  initFormSubmit();

  var tgl = document.getElementById('tanggal_bai');
  if (tgl && !tgl.value) {
    tgl.value = new Date().toISOString().split('T')[0];
  }
});