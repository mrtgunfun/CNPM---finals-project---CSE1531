// Sprylo — light interaction (no framework)
(function () {
  // Live Store Search (works across all pages with .search)
  const SEARCH_CATALOG = [
    { name: 'PC Gaming NTH-01 (i5 12400F / 16GB / RTX 3060)', category: 'PC Build sẵn', price: '14.990.000đ', img: 'image/pcgaming.jpg', href: 'product.html', tags: 'pc gaming may tinh choi game core i5 rtx 3060' },
    { name: 'PC Gaming Core i9 / VGA RTX 4090', category: 'PC Build sẵn', price: '69.990.000đ', img: 'image/corei9.jpg', href: 'product.html', tags: 'pc gaming high end core i9 rtx 4090' },
    { name: 'PC Office NTH-02 (i3 12100 / 8GB / 256GB SSD)', category: 'PC Văn phòng', price: '6.490.000đ', img: 'image/pcoffice.jpg', href: 'pc-build.html', tags: 'pc van phong office core i3 hoc tap' },
    { name: 'VGA ASUS ROG Strix GeForce RTX 4070 Ti', category: 'Card màn hình', price: '24.590.000đ', img: 'image/images (1).jpg', href: 'linh-kien.html', tags: 'vga card man hinh do hoa asus rog strix rtx 4070 ti' },
    { name: 'VGA ASUS Dual GeForce RTX 4060 OC 8GB', category: 'Card màn hình', price: '8.490.000đ', img: 'image/vga.jpg', href: 'linh-kien.html', tags: 'vga card man hinh asus rtx 4060' },
    { name: 'CPU Intel Core i5-12400F', category: 'Vi xử lý', price: '3.390.000đ', img: 'image/cpu.jpg', href: 'linh-kien.html', tags: 'cpu chip vi xu ly intel core i5 12400f' },
    { name: 'Mainboard MSI PRO B760M-E DDR4', category: 'Bo mạch chủ', price: '2.490.000đ', img: 'image/mainboard.jpg', href: 'linh-kien.html', tags: 'mainboard bo mach chu msi b760m' },
    { name: 'RAM Kingston Fury 16GB DDR5 5200MHz', category: 'RAM', price: '1.590.000đ', img: 'image/ram.jpg', href: 'linh-kien.html', tags: 'ram bo nho kingston fury ddr5 16gb' },
    { name: 'RAM Corsair Vengeance LPX 16GB DDR4 3200MHz', category: 'RAM', price: '990.000đ', img: 'image/ram.jpg', href: 'linh-kien.html', tags: 'ram bo nho corsair vengeance ddr4 16gb' },
    { name: 'Ổ cứng SSD Samsung 980 PRO 1TB PCIe NVMe 4.0', category: 'Ổ SSD', price: '2.590.000đ', img: 'image/ssd.jpg', href: 'linh-kien.html', tags: 'o cung ssd samsung 980 pro 1tb nvme' },
    { name: 'Ổ cứng SSD Kingston NV2 500GB M.2 NVMe Gen 4', category: 'Ổ SSD', price: '1.090.000đ', img: 'image/ssd.jpg', href: 'linh-kien.html', tags: 'o cung ssd kingston nv2 500gb nvme' },
    { name: 'Tản nhiệt nước AIO Corsair', category: 'Tản nhiệt', price: '3.290.000đ', img: 'image/cooler.jpg', href: 'linh-kien.html', tags: 'tan nhiet nuoc aio corsair cooler' },
    { name: 'Nguồn máy tính MSI MAG A650BN 650W', category: 'Nguồn PSU', price: '1.250.000đ', img: 'image/psu.jpg', href: 'linh-kien.html', tags: 'nguon may tinh psu msi 650w' },
    { name: 'Màn hình Gaming LG UltraGear 24" 144Hz IPS 1ms', category: 'Màn hình', price: '3.490.000đ', img: 'image/lg144hz.jpg', href: 'gear.html', tags: 'man hinh gaming lg ultragear 144hz' },
    { name: 'Màn hình Dell UltraSharp U2723QE 27" 4K IPS', category: 'Màn hình', price: '12.990.000đ', img: 'image/dell.jpg', href: 'gear.html', tags: 'man hinh do hoa dell ultrasharp 27 4k' },
    { name: 'Bàn phím cơ không dây Aula F87 (RGB)', category: 'Phụ kiện', price: '990.000đ', img: 'image/aulaf87.jpg', href: 'gear.html', tags: 'ban phim co aula f87 phu kien gear' },
    { name: 'Bàn phím cơ AKKO 3098B Multi-modes', category: 'Phụ kiện', price: '1.890.000đ', img: 'image/akko.jpg', href: 'gear.html', tags: 'ban phim co akko 3098b phu kien gear' },
    { name: 'Chuột Gaming Logitech G Pro X Superlight', category: 'Phụ kiện', price: '3.190.000đ', img: 'image/gprox.jpg', href: 'gear.html', tags: 'chuot gaming logitech g pro x phu kien gear' },
    { name: 'Chuột Razer DeathAdder V3 Pro', category: 'Phụ kiện', price: '3.490.000đ', img: 'image/gprox.jpg', href: 'gear.html', tags: 'chuot gaming razer deathadder phu kien gear' },
    { name: 'Tai nghe Gaming HyperX Cloud II 7.1 Surround', category: 'Phụ kiện', price: '1.990.000đ', img: 'image/tainghe.jpg', href: 'gear.html', tags: 'tai nghe gaming hyperx cloud 7.1 phu kien gear' }
  ];

  const QUICK_TAGS = ['RAM', 'Ổ SSD', 'Màn hình 144Hz', 'RTX 4070 Ti', 'PC Gaming', 'Bàn phím cơ'];

  function normalizeVi(str) {
    return String(str || '')
      .toLowerCase()
      .replace(/đ/g, 'd')
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .trim();
  }

  function escapeHtml(str) {
    return String(str || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  document.querySelectorAll('form.search').forEach((form) => {
    const input = form.querySelector('input');
    if (!input) return;

    form.removeAttribute('onsubmit');
    const resultsBox = document.createElement('div');
    resultsBox.className = 'search-results';
    resultsBox.hidden = true;
    resultsBox.setAttribute('role', 'region');
    resultsBox.setAttribute('aria-label', 'Kết quả tìm kiếm');
    form.appendChild(resultsBox);

    let currentMatches = [];

    function renderResults(rawQuery) {
      const q = normalizeVi(rawQuery);
      if (!q) {
        currentMatches = [];
        resultsBox.innerHTML =
          '<div class="search-results-head"><span>Tìm kiếm nhanh</span></div>' +
          '<div class="search-tags">' +
          QUICK_TAGS.map((t) => `<button type="button" class="search-tag-btn" data-tag="${escapeHtml(t)}">${escapeHtml(t)}</button>`).join('') +
          '</div>';
        resultsBox.hidden = false;
        return;
      }

      const terms = q.split(/\s+/).filter(Boolean);
      currentMatches = SEARCH_CATALOG.filter((item) => {
        const hay = normalizeVi(`${item.name} ${item.category} ${item.tags}`);
        return terms.every((term) => hay.includes(term));
      }).slice(0, 7);

      if (currentMatches.length === 0) {
        resultsBox.innerHTML =
          `<div class="search-empty">Không tìm thấy sản phẩm cho "<strong>${escapeHtml(rawQuery)}</strong>".<br/><small>Thử tìm: RAM, Ổ SSD, RTX 4070 Ti, Màn hình, PC Gaming…</small></div>`;
        resultsBox.hidden = false;
        return;
      }

      resultsBox.innerHTML =
        `<div class="search-results-head"><span>Kết quả cho "${escapeHtml(rawQuery)}"</span><span>${currentMatches.length} sản phẩm</span></div>` +
        '<div class="search-result-list">' +
        currentMatches.map((item, idx) =>
          `<a href="${escapeHtml(item.href)}" class="search-result-item${idx === 0 ? ' is-highlighted' : ''}">` +
          `<div class="search-result-thumb"><img src="${escapeHtml(item.img)}" alt="${escapeHtml(item.name)}" /></div>` +
          `<div class="search-result-info"><span class="search-result-cat">${escapeHtml(item.category)}</span><div class="search-result-name">${escapeHtml(item.name)}</div></div>` +
          `<span class="search-result-price">${escapeHtml(item.price)}</span>` +
          '</a>'
        ).join('') +
        '</div>';
      resultsBox.hidden = false;
    }

    input.addEventListener('focus', () => renderResults(input.value));
    input.addEventListener('input', () => renderResults(input.value));

    resultsBox.addEventListener('click', (e) => {
      const tagBtn = e.target.closest('.search-tag-btn');
      if (!tagBtn) return;
      input.value = tagBtn.dataset.tag || '';
      renderResults(input.value);
      input.focus();
    });

    form.addEventListener('submit', (e) => {
      e.preventDefault();
      renderResults(input.value);
      if (input.value.trim() && currentMatches.length > 0 && resultsBox.hidden === false) {
        const firstLink = resultsBox.querySelector('.search-result-item');
        if (firstLink && document.activeElement === form.querySelector('button[type="submit"]')) {
          window.location.href = firstLink.getAttribute('href');
        }
      }
    });

    document.addEventListener('click', (e) => {
      if (!form.contains(e.target)) {
        resultsBox.hidden = true;
      }
    });

    input.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        resultsBox.hidden = true;
        input.blur();
      } else if (e.key === 'Enter' && currentMatches.length > 0) {
        e.preventDefault();
        window.location.href = currentMatches[0].href;
      }
    });
  });

  // Header "Danh mục sản phẩm" dropdown (Category Headings across all pages)
  const navBar = document.querySelector('.nav-bar');
  const catsToggle = document.getElementById('all-cats-toggle') || document.querySelector('.nav-bar .all-cats');

  if (navBar && catsToggle) {
    // Normalize button text across all pages
    const labelSpan = catsToggle.querySelector('span');
    if (labelSpan) {
      labelSpan.textContent = 'Danh mục sản phẩm';
    } else {
      catsToggle.innerHTML = `
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
        <span>Danh mục sản phẩm</span>
        <svg class="cats-chevron" width="12" height="12" viewBox="0 0 12 12" fill="none" aria-hidden="true"><path d="M2.5 4.5L6 8l3.5-3.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>
      `;
    }
    catsToggle.setAttribute('aria-expanded', 'false');

    const oldMega = document.getElementById('cats-mega');
    if (oldMega) oldMega.remove();

    const CATEGORY_TREE = [
      {
        id: 'pc-gaming',
        label: 'PC GAMING',
        href: 'pc-build.html',
        groups: [
          { title: 'PC Gaming theo cấu hình', href: 'pc-build.html', items: ['PC Gaming Phổ Thông (i3 / i5)', 'PC Gaming Tầm Trung (RTX 3060 / 4060)', 'PC Gaming Cao Cấp (i7 / i9 / RTX 4090)'] },
          { title: 'PC Gaming theo mức giá', href: 'pc-build.html', items: ['PC Gaming Dưới 15 Triệu', 'PC Gaming 15 - 30 Triệu', 'PC Gaming Trên 30 Triệu'] },
          { title: 'PC Gaming Nổi Bật', href: 'pc-build.html', items: ['PC Gaming NTH-01', 'PC Gaming NTH-04 (AMD)', 'PC Gaming Core i9'] }
        ]
      },
      {
        id: 'pc-workstation',
        label: 'PC WORKSTATION 2D 3D',
        href: 'pc-build.html',
        groups: [
          { title: 'PC Thiết Kế & Render 3D', href: 'pc-build.html', items: ['PC Creator NTH-03 (i7 / RTX 4070)', 'PC Workstation NTH-06 (i9 / RTX 4090)'] },
          { title: 'PC Dựng Phim & AI', href: 'pc-build.html', items: ['PC Edit Video 4K Premiere', 'PC Chạy AI / Deep Learning'] }
        ]
      },
      {
        id: 'pc-amd',
        label: 'PC AMD GAMING',
        href: 'pc-build.html',
        groups: [
          { title: 'PC AMD Ryzen', href: 'pc-build.html', items: ['PC Ryzen 5 7600 / RX 7600', 'PC Ryzen 7 7800X3D Gaming'] }
        ]
      },
      {
        id: 'pc-mini',
        label: 'PC MINI',
        href: 'pc-build.html',
        groups: [
          { title: 'Mini PC Nhỏ Gọn', href: 'pc-build.html', items: ['Mini PC NTH-05 (i5 13400)', 'Mini PC Văn Phòng Tiết Kiệm'] }
        ]
      },
      {
        id: 'pc-office',
        label: 'PC VĂN PHÒNG',
        href: 'pc-build.html',
        groups: [
          { title: 'PC Văn Phòng & Học Tập', href: 'pc-build.html', items: ['PC Office NTH-02 (i3 12100)', 'PC Kế Toán - Doanh Nghiệp'] }
        ]
      },
      {
        id: 'linh-kien',
        label: 'Linh kiện máy tính',
        href: 'linh-kien.html',
        groups: [
          { title: 'CPU - Vi xử lý', href: 'linh-kien.html', items: ['CPU Intel Core', 'CPU AMD Ryzen'] },
          { title: 'Mainboard - Bo Mạch Chủ', href: 'linh-kien.html', items: ['Mainboard Cho CPU Intel', 'Mainboard Cho CPU AMD'] },
          { title: 'RAM - Bộ Nhớ Trong', href: 'linh-kien.html', items: ['RAM DDR4 3200MHz', 'RAM DDR5 5200MHz - 6000MHz'] },
          { title: 'VGA - Card Màn Hình', href: 'linh-kien.html', items: ['VGA NVIDIA GeForce', 'VGA AMD Radeon', 'VGA RTX 4060 / 4070 Ti'] },
          { title: 'Ổ Cứng (SSD, HDD)', href: 'linh-kien.html', items: ['Ổ Cứng SSD NVMe', 'Ổ Cứng HDD'] },
          { title: 'Tản Nhiệt', href: 'linh-kien.html', items: ['Tản Nhiệt Khí', 'Tản Nhiệt Nước AIO', 'Quạt Tản Nhiệt'] },
          { title: 'Vỏ Case', href: 'linh-kien.html', items: ['Case Mid Tower', 'Case Bể Cá Kính Cường Lực'] },
          { title: 'Nguồn (PSU)', href: 'linh-kien.html', items: ['Nguồn 550W - 650W', 'Nguồn 750W - 1000W 80 Plus'] },
          { title: 'Combo Linh Kiện PC', href: 'linh-kien.html', items: ['Combo CPU + Mainboard', 'Combo Nâng Cấp PC'] }
        ]
      },
      {
        id: 'monitor',
        label: 'Màn hình máy tính',
        href: 'gear.html',
        groups: [
          { title: 'Màn Hình Gaming', href: 'gear.html', items: ['Màn hình LG UltraGear 144Hz', 'Màn hình 24" - 27" IPS 1ms'] },
          { title: 'Màn Hình Đồ Họa', href: 'gear.html', items: ['Màn hình Dell UltraSharp 4K', 'Màn hình Chuẩn Màu sRGB / DCI-P3'] }
        ]
      },
      {
        id: 'gear',
        label: 'Gaming Gear',
        href: 'gear.html',
        groups: [
          { title: 'Bàn Phím Cơ', href: 'gear.html', items: ['Bàn phím cơ Aula F87', 'Bàn phím cơ AKKO 3098B'] },
          { title: 'Chuột Gaming', href: 'gear.html', items: ['Logitech G Pro X Superlight', 'Razer DeathAdder V3 Pro'] },
          { title: 'Tai Nghe Gaming', href: 'gear.html', items: ['Tai nghe HyperX Cloud II 7.1'] }
        ]
      },
      {
        id: 'onsale',
        label: 'Khuyến Mãi · OnSale',
        href: 'pc-build.html',
        groups: [
          { title: 'Ưu Đãi Đang Diễn Ra', href: 'pc-build.html', items: ['Giảm đến 20% Màn hình 144Hz', 'Mã giảm 500K: KHUYENMAIPC'] }
        ]
      }
    ];

    const catsMega = document.createElement('div');
    catsMega.className = 'cats-mega';
    catsMega.id = 'cats-mega';
    catsMega.hidden = true;
    catsMega.setAttribute('role', 'region');
    catsMega.setAttribute('aria-label', 'Danh mục sản phẩm');
    catsMega.innerHTML = `
      <div class="container">
        <div class="cats-headings-panel">
          <div class="cats-ttg-sidebar">
            ${CATEGORY_TREE.map((cat, idx) => `
              <a href="${cat.href}" class="cats-ttg-item ${idx === 5 ? 'is-active' : ''}" data-cat-id="${cat.id}">
                <span>${cat.label}</span>
                <span class="cats-ttg-arrow">›</span>
              </a>
            `).join('')}
          </div>
          <div class="cats-ttg-right">
            <div class="cats-ttg-cols" id="cats-ttg-cols"></div>
          </div>
        </div>
      </div>
    `;
    navBar.appendChild(catsMega);

    const colsEl = catsMega.querySelector('#cats-ttg-cols');
    const sidebarItems = catsMega.querySelectorAll('.cats-ttg-item');

    const renderGroups = (catId) => {
      const cat = CATEGORY_TREE.find((c) => c.id === catId) || CATEGORY_TREE[5];
      colsEl.innerHTML = cat.groups.map((g) => `
        <div class="cats-ttg-group">
          <a href="${g.href}" class="cats-ttg-group-title">${g.title}</a>
          <ul class="cats-ttg-sublist">
            ${g.items.map((sub) => `<li><a href="${g.href}" class="cats-ttg-sublink">${sub}</a></li>`).join('')}
          </ul>
        </div>
      `).join('');
    };

    renderGroups('linh-kien');

    sidebarItems.forEach((item) => {
      item.addEventListener('mouseenter', () => {
        sidebarItems.forEach((i) => i.classList.remove('is-active'));
        item.classList.add('is-active');
        renderGroups(item.dataset.catId);
      });
    });

    const setCatsMenu = (open) => {
      catsMega.hidden = !open;
      catsToggle.setAttribute('aria-expanded', String(open));
    };

    catsToggle.addEventListener('click', (e) => {
      e.preventDefault();
      e.stopPropagation();
      setCatsMenu(catsMega.hidden);
    });

    document.addEventListener('click', (e) => {
      if (!catsMega.hidden && !catsMega.contains(e.target) && !catsToggle.contains(e.target)) {
        setCatsMenu(false);
      }
    });

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && !catsMega.hidden) {
        setCatsMenu(false);
        catsToggle.focus();
      }
    });
  }

  // Mobile drawer
  const drawer = document.getElementById('drawer');
  const toggle = document.querySelector('.nav-toggle');
  const close  = document.querySelector('.drawer-close');

  function setDrawer(open) {
    if (!drawer || !toggle) return;
    drawer.classList.toggle('is-open', open);
    drawer.setAttribute('aria-hidden', String(!open));
    toggle.setAttribute('aria-expanded', String(open));
    document.body.style.overflow = open ? 'hidden' : '';
  }
  toggle && toggle.addEventListener('click', () => setDrawer(!drawer.classList.contains('is-open')));
  close  && close.addEventListener('click', () => setDrawer(false));
  drawer && drawer.querySelectorAll('a').forEach((a) => a.addEventListener('click', () => setDrawer(false)));
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && drawer && drawer.classList.contains('is-open')) setDrawer(false);
  });

  // Category tabs (just visual switch)
  document.querySelectorAll('.tabs').forEach((tablist) => {
    tablist.querySelectorAll('.tab').forEach((tab) => {
      tab.addEventListener('click', () => {
        tablist.querySelectorAll('.tab').forEach((t) => {
          t.classList.remove('is-active');
          t.setAttribute('aria-selected', 'false');
        });
        tab.classList.add('is-active');
        tab.setAttribute('aria-selected', 'true');
      });
    });
  });

  // Product gallery thumbnails
  const thumbs = document.querySelectorAll('.gallery-thumbs button');
  const mainImg = document.querySelector('.gallery-main img');
  thumbs.forEach((t) => {
    t.addEventListener('click', () => {
      thumbs.forEach((x) => x.classList.remove('is-active'));
      t.classList.add('is-active');
      const src = t.querySelector('img')?.src;
      if (src && mainImg) mainImg.src = src.replace(/w=\d+/, 'w=900');
    });
  });

  // Qty +/- buttons (skip .cart-row because cart.html handles cart rows with summary updates)
  document.querySelectorAll('.qty').forEach((q) => {
    if (q.closest('.cart-row')) return;
    const input = q.querySelector('input');
    const minus = q.querySelector('[data-act="-"]');
    const plus  = q.querySelector('[data-act="+"]');
    minus && minus.addEventListener('click', () => { input.value = Math.max(1, parseInt(input.value || 1) - 1); });
    plus  && plus.addEventListener('click', () => { input.value = parseInt(input.value || 1) + 1; });
  });

  // Color swatches & option pills (visual switch)
  document.querySelectorAll('.color-swatches, .option-pills').forEach((group) => {
    group.querySelectorAll('button').forEach((b) => {
      b.addEventListener('click', () => {
        group.querySelectorAll('button').forEach((x) => x.classList.remove('is-active'));
        b.classList.add('is-active');
      });
    });
  });

  // Global Cart System (localStorage: nthpc_cart)
  const CART_KEY = 'nthpc_cart';
  const parsePrice = (txt) => parseInt(String(txt || '').replace(/\D/g, ''), 10) || 0;
  const formatVND = (amount) => Number(amount || 0).toLocaleString('vi-VN') + 'đ';

  const getCart = () => {
    try {
      const raw = localStorage.getItem(CART_KEY);
      const parsed = raw ? JSON.parse(raw) : [];
      return Array.isArray(parsed) ? parsed : [];
    } catch {
      return [];
    }
  };

  const saveCart = (items) => {
    localStorage.setItem(CART_KEY, JSON.stringify(items));
    updateBadge(items);
  };

  const updateBadge = (items = getCart()) => {
    const totalQty = items.reduce((sum, item) => sum + (parseInt(item.qty, 10) || 1), 0);
    document.querySelectorAll('.icon-btn--cart .count').forEach((el) => {
      el.textContent = totalQty;
    });
  };

  const addItem = (item) => {
    if (!item || !item.name) return;
    const items = getCart();
    const qtyToAdd = Math.max(1, parseInt(item.qty, 10) || 1);
    const variant = item.variant || 'Chính hãng · Bảo hành 36 tháng';
    const key = `${item.name}__${variant}`;
    const existing = items.find((x) => x.key === key);
    if (existing) {
      existing.qty = (parseInt(existing.qty, 10) || 1) + qtyToAdd;
      if (item.price > 0) existing.price = item.price;
      if (item.img) existing.img = item.img;
    } else {
      items.push({
        key,
        name: item.name,
        variant,
        price: item.price || 0,
        img: item.img || 'image/pcgaming.jpg',
        qty: qtyToAdd
      });
    }
    saveCart(items);
  };

  window.NTHCart = {
    get: getCart,
    save: saveCart,
    add: addItem,
    clear: () => saveCart([]),
    updateBadge,
    formatVND
  };

  updateBadge();

  document.addEventListener('click', (e) => {
    const link = e.target.closest('a');
    if (!link) return;
    const href = link.getAttribute('href') || '';

    // 1. Product card ("Thêm vào giỏ →")
    const card = link.closest('.product-card');
    if (card && href === 'cart.html') {
      const name = card.querySelector('.name')?.textContent.trim();
      const price = parsePrice(card.querySelector('.price .now')?.textContent);
      const img = card.querySelector('.img-wrap img')?.getAttribute('src') || 'image/pcgaming.jpg';
      const stockTxt = card.querySelector('.stock')?.textContent.trim();
      addItem({ name, price, img, variant: stockTxt || 'Chính hãng · Bảo hành 36 tháng', qty: 1 });
      return;
    }

    // 2. Mega menu product item ("Mua")
    const megaItem = link.closest('.cats-product-item');
    if (megaItem && href === 'cart.html') {
      const name = megaItem.querySelector('.cats-product-name')?.textContent.trim();
      const price = parsePrice(megaItem.querySelector('.cats-product-price')?.textContent);
      const img = megaItem.querySelector('.cats-product-thumb img')?.getAttribute('src') || 'image/pcgaming.jpg';
      const tag = megaItem.querySelector('.cats-product-tag')?.textContent.trim();
      addItem({ name, price, img, variant: tag ? `Danh mục: ${tag}` : 'Chính hãng', qty: 1 });
      return;
    }

    // 3. Product detail page ("Thêm vào giỏ →" or "Mua ngay")
    const pdpCta = link.closest('.pdp-cta');
    if (pdpCta && (href === 'cart.html' || href === 'checkout.html')) {
      const name = document.getElementById('pdp-title')?.textContent.trim()
        || document.querySelector('.pdp-info h1')?.textContent.trim();
      const priceEl = document.getElementById('product-price');
      const price = priceEl?.dataset.unitPrice
        ? parseInt(priceEl.dataset.unitPrice, 10)
        : parsePrice(priceEl?.textContent);
      const img = document.getElementById('main-img')?.getAttribute('src')
        || document.querySelector('.gallery-main img')?.getAttribute('src')
        || 'image/pcgaming.jpg';
      const qty = parseInt(pdpCta.querySelector('.qty input')?.value, 10) || 1;
      const activeOpts = Array.from(document.querySelectorAll('#pdp-options-container .option-pills button.is-active, .pdp-info .option-pills button.is-active'))
        .map((b) => b.textContent.trim())
        .filter(Boolean);
      const catText = document.getElementById('pdp-category')?.textContent.replace(/^⚡\s*/, '').trim();
      const variant = activeOpts.length > 0 ? activeOpts.join(' · ') : (catText || 'Chính hãng · Bảo hành 36 tháng');
      addItem({ name, price, img, variant, qty });
    }
  });
  // Shop toolbar sort (pc-build.html, gear.html, etc.)
  document.querySelectorAll('.shop-toolbar select').forEach((select) => {
    if (select.id === 'lk-sort-select') return;
    const shopSection = select.closest('.shop-layout, .section, main') || document;
    const grid = shopSection.querySelector('.shop-grid');
    if (!grid) return;

    const cards = Array.from(grid.querySelectorAll('.product-card'));
    cards.forEach((card, i) => {
      card.dataset.origIndex = String(i);
    });

    const getCardPrice = (card) => {
      const attr = parseInt(card.dataset.price || '', 10);
      if (!isNaN(attr) && attr > 0) return attr;
      return parsePrice(card.querySelector('.price .now')?.textContent);
    };

    const getCardRating = (card) => {
      const starsText = card.querySelector('.stars')?.textContent || '';
      const fullStars = (starsText.match(/★/g) || []).length;
      const reviews = parseInt(card.querySelector('.stars .count')?.textContent.replace(/\D/g, '') || '0', 10) || 0;
      return fullStars * 10000 + reviews;
    };

    const getCardReviews = (card) => {
      return parseInt(card.querySelector('.stars .count')?.textContent.replace(/\D/g, '') || '0', 10) || 0;
    };

    select.addEventListener('change', () => {
      const val = select.value.toLowerCase();
      const sorted = Array.from(grid.querySelectorAll('.product-card'));

      sorted.sort((a, b) => {
        if (val.includes('thấp đến cao')) {
          return getCardPrice(a) - getCardPrice(b);
        }
        if (val.includes('cao đến thấp')) {
          return getCardPrice(b) - getCardPrice(a);
        }
        if (val.includes('đánh giá')) {
          return getCardRating(b) - getCardRating(a);
        }
        if (val.includes('mới nhất')) {
          const aNew = (a.querySelector('.badge')?.textContent || '').toLowerCase().includes('new') ? 1 : 0;
          const bNew = (b.querySelector('.badge')?.textContent || '').toLowerCase().includes('new') ? 1 : 0;
          if (bNew !== aNew) return bNew - aNew;
          return parseInt(b.dataset.origIndex, 10) - parseInt(a.dataset.origIndex, 10);
        }
        if (val.includes('bán chạy')) {
          return getCardReviews(b) - getCardReviews(a);
        }
        return parseInt(a.dataset.origIndex, 10) - parseInt(b.dataset.origIndex, 10);
      });

      sorted.forEach((card) => grid.appendChild(card));
    });
  });
  // Global Validation Helpers
  const isValidEmail = (val) => /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(String(val || '').trim());
  const isValidPhoneVN = (val) => {
    const cleaned = String(val || '').replace(/[\s.-]/g, '');
    return /^(0|\+84)(3|5|7|8|9)\d{8}$/.test(cleaned) || /^0\d{9,10}$/.test(cleaned);
  };
  const isValidName = (val) => {
    const s = String(val || '').trim();
    return s.length >= 2 && /[a-zA-ZÀ-ỹ]/.test(s);
  };

  const clearFieldError = (input) => {
    if (!input) return;
    input.classList.remove('is-invalid');
    const next = input.parentElement?.querySelector('.field-error');
    if (next) next.remove();
  };

  const setFieldError = (input, msg) => {
    if (!input) return;
    clearFieldError(input);
    input.classList.add('is-invalid');
    const err = document.createElement('div');
    err.className = 'field-error';
    err.textContent = msg;
    input.insertAdjacentElement('afterend', err);
  };

  window.NTHValidate = { isValidEmail, isValidPhoneVN, isValidName, setFieldError, clearFieldError };

  // Newsletter form validation (index.html)
  document.querySelectorAll('.newsletter-form').forEach((form) => {
    form.setAttribute('novalidate', '');
    const emailInput = form.querySelector('input[type="email"]');
    const btn = form.querySelector('button[type="submit"]');
    emailInput && emailInput.addEventListener('input', () => clearFieldError(emailInput));
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      if (!emailInput) return;
      const val = emailInput.value.trim();
      if (!val) {
        setFieldError(emailInput, 'Vui lòng nhập địa chỉ email.');
        emailInput.focus();
        return;
      }
      if (!isValidEmail(val)) {
        setFieldError(emailInput, 'Email không đúng định dạng (VD: ten@gmail.com).');
        emailInput.focus();
        return;
      }
      clearFieldError(emailInput);
      if (btn) btn.textContent = 'Đã gửi ✓';
      emailInput.value = '';
    });
  });

  // Contact support form validation (contact.html)
  const contactCardForm = document.querySelector('#gui-yeu-cau form');
  if (contactCardForm) {
    contactCardForm.setAttribute('novalidate', '');
    const nameInput = contactCardForm.querySelector('input[type="text"]');
    const phoneInput = contactCardForm.querySelector('input[type="tel"]');
    const emailInput = contactCardForm.querySelector('input[type="email"]');
    const msgInput = contactCardForm.querySelector('textarea');

    [nameInput, phoneInput, emailInput, msgInput].forEach((el) => {
      el && el.addEventListener('input', () => clearFieldError(el));
    });

    contactCardForm.addEventListener('submit', (e) => {
      e.preventDefault();
      let firstInvalid = null;

      if (!isValidName(nameInput?.value)) {
        setFieldError(nameInput, 'Vui lòng nhập họ và tên hợp lệ (ít nhất 2 ký tự).');
        firstInvalid = firstInvalid || nameInput;
      } else {
        clearFieldError(nameInput);
      }

      if (!isValidPhoneVN(phoneInput?.value)) {
        setFieldError(phoneInput, 'Số điện thoại không đúng định dạng (10–11 số, bắt đầu bằng 0).');
        firstInvalid = firstInvalid || phoneInput;
      } else {
        clearFieldError(phoneInput);
      }

      const emailVal = emailInput?.value.trim() || '';
      if (emailVal && !isValidEmail(emailVal)) {
        setFieldError(emailInput, 'Email không đúng định dạng (VD: ten@gmail.com).');
        firstInvalid = firstInvalid || emailInput;
      } else {
        clearFieldError(emailInput);
      }

      if ((msgInput?.value.trim() || '').length < 10) {
        setFieldError(msgInput, 'Vui lòng nhập nội dung chi tiết ít nhất 10 ký tự.');
        firstInvalid = firstInvalid || msgInput;
      } else {
        clearFieldError(msgInput);
      }

      if (firstInvalid) {
        firstInvalid.focus();
        return;
      }

      alert('Cảm ơn bạn! Yêu cầu hỗ trợ đã được gửi thành công.');
      contactCardForm.reset();
    });
  }
document.addEventListener('click', function (e) {
  const link = e.target.closest('.product-card a');
  if (!link) return;

  const href = link.getAttribute('href') || '';
  if (!href.includes('product.html')) return;

  const card = link.closest('.product-card');
  if (!card) return;

  const nameEl = card.querySelector('.name');
  const imgEl = card.querySelector('img');
  const priceEl = card.querySelector('.price .now');

  const prodName = nameEl ? nameEl.textContent.trim() : '';
  const prodImg = imgEl ? imgEl.getAttribute('src') : '';
  const prodPrice = priceEl ? priceEl.textContent.trim() : '';

  // Lấy id từ URL nếu đã có, hoặc tự ánh xạ theo tên sản phẩm
  let prodId = card.dataset.id || '';
  if (!prodId && href.includes('id=')) {
    try {
      prodId = new URL(href, window.location.href).searchParams.get('id') || '';
    } catch (err) {}
  }

  if (!prodId && prodName) {
    const n = prodName.toLowerCase();
    if (n.includes('nth-01')) prodId = 'pc-gaming-nth01';
    else if (n.includes('nth-02')) prodId = 'pc-office-nth02';
    else if (n.includes('nth-03')) prodId = 'pc-creator-nth03';
    else if (n.includes('nth-04')) prodId = 'pc-gaming-nth04';
    else if (n.includes('nth-05')) prodId = 'pc-mini-nth05';
    else if (n.includes('nth-06') || n.includes('14900k')) prodId = 'pc-gaming-corei9';
    else if (n.includes('nth-07')) prodId = 'pc-gaming-nth07';
    else if (n.includes('nth-08')) prodId = 'pc-gaming-nth08';
    else if (n.includes('nth-09')) prodId = 'pc-office-nth09';
    else if (n.includes('nth-10')) prodId = 'pc-gaming-nth10';
    else if (n.includes('nth-11')) prodId = 'pc-creator-nth11';
    else if (n.includes('nth-12')) prodId = 'pc-gaming-nth12';
    else if (n.includes('nth-13')) prodId = 'pc-office-nth13';
    else if (n.includes('nth-14')) prodId = 'pc-gaming-nth14';
    else if (n.includes('nth-15')) prodId = 'pc-creator-nth15';
    else if (n.includes('nth-16')) prodId = 'pc-gaming-nth16';
    else if (n.includes('nth-17')) prodId = 'pc-office-nth17';
    else if (n.includes('nth-18')) prodId = 'pc-workstation-nth18';
    else if (n.includes('4070 ti')) prodId = 'vga-rtx4070ti';
    else if (n.includes('4060')) prodId = 'vga-rtx4060';
    else if (n.includes('14600k')) prodId = 'cpu-i5-14600k';
    else if (n.includes('7800x3d')) prodId = 'cpu-r7-7800x3d';
    else if (n.includes('b760m')) prodId = 'main-b760m';
    else if (n.includes('kingston') || n.includes('ddr5')) prodId = 'ram-kingston-fury-16gb';
    else if (n.includes('corsair') && n.includes('ram')) prodId = 'ram-corsair-ddr4';
    else if (n.includes('980 pro') || n.includes('ssd')) prodId = 'ssd-samsung-980-pro-1tb';
    else if (n.includes('a750gl') || n.includes('nguồn')) prodId = 'psu-msi-750w';
    else if (n.includes('h100i') || n.includes('tản nhiệt')) prodId = 'aio-corsair';
    else if (n.includes('aula f87')) prodId = 'kb-aula-f87';
    else if (n.includes('g pro x') || n.includes('superlight')) prodId = 'mouse-logitech-gprox';
    else if (n.includes('ultragear') || n.includes('144hz')) prodId = 'monitor-lg-144hz';
    else if (n.includes('hyperx') || n.includes('cloud ii')) prodId = 'headset-71-surround';
    else if (n.includes('akko') || n.includes('3098b')) prodId = 'kb-akko-3098b';
    else if (n.includes('dell') || n.includes('u2723qe')) prodId = 'monitor-dell-u2723qe';
  }

  try {
    localStorage.setItem('nthpc_selected_product', JSON.stringify({
      id: prodId,
      name: prodName,
      img: prodImg,
      price: prodPrice
    }));
  } catch (err) {}

  if (prodId) {
    e.preventDefault();
    window.location.href = 'product.html?id=' + encodeURIComponent(prodId);
  }
});
})();
