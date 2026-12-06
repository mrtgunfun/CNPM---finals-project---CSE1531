// NTH PC — Storefront Interaction & Sync
(function () {
  // Header "Danh mục sản phẩm" dropdown
  const navBar = document.querySelector('.nav-bar');
  const catsToggle = document.getElementById('all-cats-toggle') || document.querySelector('.nav-bar .all-cats');

  if (navBar && catsToggle) {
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

  // Category tabs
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
    minus && minus.addEventListener('click', () => { input.value = Math.max(1, parseInt(input.value || 1, 10) - 1); });
    plus  && plus.addEventListener('click', () => { input.value = parseInt(input.value || 1, 10) + 1; });
  });

  // Color swatches & option pills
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

  // Shop toolbar sort
  document.querySelectorAll('.shop-toolbar select').forEach((select) => {
    if (select.id === 'lk-sort-select' || select.id === 'gear-sort-select') return;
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
        if (val.includes('thấp đến cao')) return getCardPrice(a) - getCardPrice(b);
        if (val.includes('cao đến thấp')) return getCardPrice(b) - getCardPrice(a);
        if (val.includes('đánh giá')) return getCardRating(b) - getCardRating(a);
        if (val.includes('mới nhất')) {
          const aNew = (a.querySelector('.badge')?.textContent || '').toLowerCase().includes('new') ? 1 : 0;
          const bNew = (b.querySelector('.badge')?.textContent || '').toLowerCase().includes('new') ? 1 : 0;
          if (bNew !== aNew) return bNew - aNew;
          return parseInt(b.dataset.origIndex, 10) - parseInt(a.dataset.origIndex, 10);
        }
        if (val.includes('bán chạy')) return getCardReviews(b) - getCardReviews(a);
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

  // Product card click -> save selected product & navigate with ?id=...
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
      else if (n.includes('razer') || n.includes('deathadder')) prodId = 'mouse-razer-dav3';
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

/* ==========================================================================
   ĐỒNG BỘ GIÁ BÁN, TỒN KHO & THANH TÌM KIẾM DÙNG CHUNG (TRỪ ADMIN & STAFF)
   ========================================================================== */
(function () {
  const currentPage = window.location.pathname.toLowerCase();
  if (currentPage.includes('admin') || currentPage.includes('staff')) return;

  const OVERRIDES_KEY = 'nthpc_product_overrides';
  const STAFF_INV_KEY = 'nthpc_staff_inventory';
  const HOME_IMAGES_KEY = 'nthpc_home_images';

  const BASE_SEARCH_CATALOG = [
    { id: 'pc-gaming-nth01', name: 'PC Gaming NTH-01 (i5 12400F / 16GB / RTX 3060)', category: 'PC Build sẵn', price: 14990000, oldPrice: 16500000, stock: 15, img: 'https://images.pexels.com/photos/33693626/pexels-photo-33693626.jpeg?auto=compress&cs=tinysrgb&w=900', fallback: 'image/pcgaming.jpg' },
    { id: 'pc-office-nth02', name: 'PC Office NTH-02 (i3 12100 / 8GB / 256GB SSD)', category: 'PC Build sẵn', price: 6490000, oldPrice: 7200000, stock: 25, img: 'image/pcoffice.jpg', fallback: 'image/pcoffice.jpg' },
    { id: 'pc-creator-nth03', name: 'PC Creator NTH-03 (i7 13700K / 32GB / RTX 4070)', category: 'PC Build sẵn', price: 32990000, oldPrice: null, stock: 5, img: 'https://images.pexels.com/photos/33644852/pexels-photo-33644852.jpeg?auto=compress&cs=tinysrgb&w=900', fallback: 'image/corei9.jpg' },
    { id: 'pc-gaming-nth04', name: 'PC Gaming NTH-04 (Ryzen 5 7600 / 16GB / RX 7600)', category: 'PC Build sẵn', price: 17490000, oldPrice: 18990000, stock: 8, img: 'https://images.pexels.com/photos/38388050/pexels-photo-38388050.jpeg?auto=compress&cs=tinysrgb&w=900', fallback: 'image/pcgaming.jpg' },
    { id: 'pc-mini-nth05', name: 'Mini PC NTH-05 (i5 13400 / 16GB / 512GB SSD)', category: 'PC Build sẵn', price: 11290000, oldPrice: null, stock: 18, img: 'https://images.pexels.com/photos/32755751/pexels-photo-32755751.jpeg?auto=compress&cs=tinysrgb&w=900', fallback: 'image/pcoffice.jpg' },
    { id: 'pc-gaming-corei9', name: 'PC Workstation NTH-06 (i9 14900K / 64GB / RTX 4090)', category: 'PC Build sẵn', price: 54990000, oldPrice: 59990000, stock: 3, img: 'https://images.unsplash.com/photo-1587202372583-49330a15584d?auto=format&fit=crop&w=900&q=80', fallback: 'image/corei9.jpg' },
    { id: 'vga-rtx4070ti', name: 'VGA ASUS ROG Strix GeForce RTX 4070 Ti 12GB GDDR6X', category: 'Linh kiện PC', price: 24590000, oldPrice: 26990000, stock: 8, img: 'image/rtx4070ti.jpg', fallback: 'image/vga.jpg' },
    { id: 'vga-rtx4060', name: 'VGA GIGABYTE GeForce RTX 4060 EAGLE OC 8GB GDDR6', category: 'Linh kiện PC', price: 8490000, oldPrice: 9290000, stock: 16, img: 'image/vga.jpg', fallback: 'image/vga.jpg' },
    { id: 'cpu-i5-14600k', name: 'CPU Intel Core i5-14600K (Up to 5.3GHz, 14 Nhân 20 Luồng)', category: 'Linh kiện PC', price: 8290000, oldPrice: 8990000, stock: 22, img: 'image/cpu.jpg', fallback: 'image/cpu.jpg' },
    { id: 'cpu-r7-7800x3d', name: 'CPU AMD Ryzen 7 7800X3D (Up to 5.0GHz, 8 Nhân 16 Luồng)', category: 'Linh kiện PC', price: 10490000, oldPrice: 11500000, stock: 11, img: 'image/cpu.jpg', fallback: 'image/cpu.jpg' },
    { id: 'main-b760m', name: 'Mainboard ASUS TUF GAMING B760M-PLUS WIFI D4', category: 'Linh kiện PC', price: 3890000, oldPrice: 4390000, stock: 19, img: 'image/mainboard.jpg', fallback: 'image/mainboard.jpg' },
    { id: 'ram-kingston-fury-16gb', name: 'RAM Kingston Fury Beast 16GB (2x8GB) DDR5 5200MHz', category: 'Linh kiện PC', price: 1590000, oldPrice: 1850000, stock: 34, img: 'image/ram.jpg', fallback: 'image/ram.jpg' },
    { id: 'ram-corsair-ddr4', name: 'RAM Corsair Vengeance LPX 16GB (2x8GB) DDR4 3200MHz', category: 'Linh kiện PC', price: 990000, oldPrice: 1190000, stock: 50, img: 'image/ram.jpg', fallback: 'image/ram.jpg' },
    { id: 'ssd-samsung-980-pro-1tb', name: 'Ổ cứng SSD Samsung 980 PRO 1TB PCIe NVMe 4.0', category: 'Linh kiện PC', price: 2590000, oldPrice: 2990000, stock: 45, img: 'image/ssd.jpg', fallback: 'image/ssd.jpg' },
    { id: 'psu-msi-750w', name: 'Nguồn máy tính MSI MAG A750GL PCIE5 750W 80 Plus Gold', category: 'Linh kiện PC', price: 2490000, oldPrice: 2790000, stock: 26, img: 'image/psu.jpg', fallback: 'image/psu.jpg' },
    { id: 'aio-corsair', name: 'Tản nhiệt nước AIO Corsair iCUE H100i RGB ELITE', category: 'Linh kiện PC', price: 3290000, oldPrice: 3690000, stock: 14, img: 'image/cooler.jpg', fallback: 'image/cooler.jpg' },
    { id: 'kb-aula-f87', name: 'Bàn phím cơ không dây Aula F87 (Gasket Mount / RGB)', category: 'Màn hình & Gear', price: 990000, oldPrice: 1200000, stock: 45, img: 'image/aulaf87.jpg', fallback: 'image/aulaf87.jpg' },
    { id: 'kb-akko-3098b', name: 'Bàn phím cơ AKKO 3098B Multi-modes CS Jelly White', category: 'Màn hình & Gear', price: 1890000, oldPrice: null, stock: 50, img: 'image/akko.jpg', fallback: 'image/akko.jpg' },
    { id: 'mouse-logitech-gprox', name: 'Chuột Gaming không dây Logitech G Pro X Superlight', category: 'Màn hình & Gear', price: 3190000, oldPrice: 3500000, stock: 24, img: 'image/gprox.jpg', fallback: 'image/gprox.jpg' },
    { id: 'mouse-razer-dav3', name: 'Chuột Razer DeathAdder V3 Pro', category: 'Màn hình & Gear', price: 3490000, oldPrice: null, stock: 24, img: 'image/gprox.jpg', fallback: 'image/gprox.jpg' },
    { id: 'monitor-lg-144hz', name: 'Màn hình Gaming LG UltraGear 24" 144Hz IPS 1ms', category: 'Màn hình & Gear', price: 3490000, oldPrice: null, stock: 18, img: 'image/lg144hz.jpg', fallback: 'image/lg144hz.jpg' },
    { id: 'monitor-dell-u2723qe', name: 'Màn hình đồ họa Dell UltraSharp U2723QE 27" 4K IPS', category: 'Màn hình & Gear', price: 12990000, oldPrice: null, stock: 12, img: 'image/dell.jpg', fallback: 'image/dell.jpg' },
    { id: 'headset-71-surround', name: 'Tai nghe Gaming HyperX Cloud II 7.1 Surround Red', category: 'Màn hình & Gear', price: 1990000, oldPrice: null, stock: 36, img: 'image/tainghe.jpg', fallback: 'image/tainghe.jpg' }
  ];

  function normalizeVN(str) {
    return (str || '')
      .toLowerCase()
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .replace(/đ/g, 'd')
      .trim();
  }

  function formatVND(num) {
    return Number(num).toLocaleString('vi-VN') + 'đ';
  }

  function detectProductId(nameText) {
    const n = (nameText || '').toLowerCase();
    if (n.includes('nth-01')) return 'pc-gaming-nth01';
    if (n.includes('nth-02')) return 'pc-office-nth02';
    if (n.includes('nth-03')) return 'pc-creator-nth03';
    if (n.includes('nth-04')) return 'pc-gaming-nth04';
    if (n.includes('nth-05')) return 'pc-mini-nth05';
    if (n.includes('nth-06') || n.includes('14900k')) return 'pc-gaming-corei9';
    if (n.includes('nth-07')) return 'pc-gaming-nth07';
    if (n.includes('nth-08')) return 'pc-gaming-nth08';
    if (n.includes('nth-09')) return 'pc-office-nth09';
    if (n.includes('nth-10')) return 'pc-gaming-nth10';
    if (n.includes('nth-11')) return 'pc-creator-nth11';
    if (n.includes('nth-12')) return 'pc-gaming-nth12';
    if (n.includes('nth-13')) return 'pc-office-nth13';
    if (n.includes('nth-14')) return 'pc-gaming-nth14';
    if (n.includes('nth-15')) return 'pc-creator-nth15';
    if (n.includes('nth-16')) return 'pc-gaming-nth16';
    if (n.includes('nth-17')) return 'pc-office-nth17';
    if (n.includes('nth-18')) return 'pc-workstation-nth18';
    if (n.includes('4070 ti')) return 'vga-rtx4070ti';
    if (n.includes('4060')) return 'vga-rtx4060';
    if (n.includes('14600k')) return 'cpu-i5-14600k';
    if (n.includes('7800x3d')) return 'cpu-r7-7800x3d';
    if (n.includes('b760m')) return 'main-b760m';
    if (n.includes('kingston') || n.includes('ddr5')) return 'ram-kingston-fury-16gb';
    if (n.includes('corsair') && n.includes('ram')) return 'ram-corsair-ddr4';
    if (n.includes('980 pro') || n.includes('ssd')) return 'ssd-samsung-980-pro-1tb';
    if (n.includes('a750gl') || n.includes('nguồn')) return 'psu-msi-750w';
    if (n.includes('h100i') || n.includes('tản nhiệt') || n.includes('aio corsair')) return 'aio-corsair';
    if (n.includes('aula f87')) return 'kb-aula-f87';
    if (n.includes('g pro x') || n.includes('superlight')) return 'mouse-logitech-gprox';
    if (n.includes('razer') || n.includes('deathadder')) return 'mouse-razer-dav3';
    if (n.includes('ultragear') || n.includes('144hz')) return 'monitor-lg-144hz';
    if (n.includes('hyperx') || n.includes('cloud ii')) return 'headset-71-surround';
    if (n.includes('akko') || n.includes('3098b')) return 'kb-akko-3098b';
    if (n.includes('dell') || n.includes('u2723qe')) return 'monitor-dell-u2723qe';
    return '';
  }

  function getMergedOverrides() {
    let overrides = {};
    try {
      overrides = JSON.parse(localStorage.getItem(OVERRIDES_KEY) || '{}') || {};
    } catch (e) {
      overrides = {};
    }
    try {
      const inv = JSON.parse(localStorage.getItem(STAFF_INV_KEY) || 'null');
      if (Array.isArray(inv)) {
        inv.forEach((item) => {
          const id = item.id || detectProductId(item.name);
          if (!id) return;
          overrides[id] = Object.assign({}, overrides[id] || {}, {
            id,
            name: item.name,
            category: item.category,
            price: Number(item.price),
            stock: Number(item.stock),
            img: item.img
          });
        });
      }
    } catch (e) {}
    return overrides;
  }

  function getSyncedSearchCatalog() {
    const overrides = getMergedOverrides();
    const map = new Map();

    BASE_SEARCH_CATALOG.forEach((p) => {
      const ov = overrides[p.id];
      map.set(p.id, ov ? Object.assign({}, p, {
        price: typeof ov.price === 'number' && ov.price > 0 ? ov.price : p.price,
        stock: typeof ov.stock === 'number' && ov.stock >= 0 ? ov.stock : p.stock,
        img: ov.img || p.img
      }) : Object.assign({}, p));
    });

    Object.keys(overrides).forEach((id) => {
      if (!map.has(id) && overrides[id] && overrides[id].name) {
        map.set(id, overrides[id]);
      }
    });

    return Array.from(map.values());
  }

  let isApplying = false;
  function applyStaffOverrides() {
    if (isApplying) return;
    isApplying = true;
    try {
      const overrides = getMergedOverrides();
      const capturedImages = {};

      document.querySelectorAll('.product-card').forEach((card) => {
        const nameEl = card.querySelector('.name');
        const imgEl = card.querySelector('img');
        if (!nameEl) return;

        const prodId = card.dataset.id || detectProductId(nameEl.textContent);
        if (!prodId) return;
        card.dataset.id = prodId;

        if (imgEl && imgEl.getAttribute('src')) {
          capturedImages[prodId] = imgEl.getAttribute('src');
        }

        const item = overrides[prodId];
        if (!item) return;

        if (typeof item.price === 'number' && item.price > 0) {
          const priceNowEl = card.querySelector('.price .now');
          if (priceNowEl) {
            const newPriceText = formatVND(item.price);
            if (priceNowEl.textContent !== newPriceText) {
              priceNowEl.textContent = newPriceText;
            }
          }
        }

        if (typeof item.stock === 'number' && item.stock >= 0) {
          const stockEl = card.querySelector('.stock');
          if (stockEl) {
            const unit = prodId.startsWith('pc-') || prodId.startsWith('mini-') ? 'bộ' : 'chiếc';
            const nextHtml = item.stock === 0
              ? '<span class="dot" style="background:#DC2626;"></span>Hết hàng · 0'
              : `<span class="dot"></span>Còn hàng · ${item.stock} ${unit}`;
            if (stockEl.innerHTML !== nextHtml) {
              stockEl.innerHTML = nextHtml;
              stockEl.style.color = item.stock === 0 ? '#DC2626' : '';
            }
          }
        }
      });

      document.querySelectorAll('.compact-card').forEach((card) => {
        const nameEl = card.querySelector('.name');
        const imgEl = card.querySelector('img');
        if (!nameEl) return;

        const prodId = card.dataset.id || detectProductId(nameEl.textContent);
        if (!prodId) return;
        card.dataset.id = prodId;

        if (imgEl && imgEl.getAttribute('src')) {
          capturedImages[prodId] = imgEl.getAttribute('src');
        }

        const item = overrides[prodId];
        if (!item) return;

        if (typeof item.price === 'number' && item.price > 0) {
          const priceEl = card.querySelector('.price');
          if (priceEl) {
            const newPriceText = formatVND(item.price);
            if (priceEl.textContent !== newPriceText) {
              priceEl.textContent = newPriceText;
            }
          }
        }

        if (typeof item.stock === 'number' && item.stock >= 0) {
          const stockEl = card.querySelector('.stock');
          if (stockEl) {
            const nextText = item.stock === 0 ? 'HẾT HÀNG · 0' : `CÒN HÀNG · ${item.stock}`;
            if (stockEl.textContent !== nextText) {
              stockEl.textContent = nextText;
              stockEl.style.color = item.stock === 0 ? '#DC2626' : '';
            }
          }
        }
      });

      if (Object.keys(capturedImages).length > 0) {
        try {
          const prev = JSON.parse(localStorage.getItem(HOME_IMAGES_KEY) || '{}') || {};
          localStorage.setItem(HOME_IMAGES_KEY, JSON.stringify(Object.assign({}, prev, capturedImages)));
        } catch (e) {}
      }
    } finally {
      isApplying = false;
    }
  }

  /* ========================================================================
     THANH TÌM KIẾM MƯỢT MÀ DÙNG CHUNG TOÀN SITE
     ======================================================================== */
  function initSmoothSearchbar() {
    const form = document.querySelector('.site-header .search');
    if (!form || form.dataset.smoothInit === '1') return;
    form.dataset.smoothInit = '1';

    form.removeAttribute('onsubmit');
    const input = form.querySelector('input');
    if (!input) return;
    input.setAttribute('autocomplete', 'off');

    const clearBtn = document.createElement('button');
    clearBtn.type = 'button';
    clearBtn.className = 'search-clear-btn';
    clearBtn.setAttribute('aria-label', 'Xóa từ khóa');
    clearBtn.textContent = '✕';
    form.appendChild(clearBtn);

    const dropdown = document.createElement('div');
    dropdown.className = 'search-dropdown';
    dropdown.setAttribute('role', 'listbox');
    form.appendChild(dropdown);

    let activeIndex = -1;
    let currentMatches = [];
    let debounceTimer = null;

    function highlightMatch(text, rawQuery) {
      const q = (rawQuery || '').trim();
      if (!q) return text;
      const escaped = q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      return text.replace(new RegExp(`(${escaped})`, 'gi'), '<mark>$1</mark>');
    }

    function openDropdown() {
      dropdown.classList.add('is-open');
    }

    function closeDropdown() {
      dropdown.classList.remove('is-open');
      activeIndex = -1;
    }

    function updateFocusedItem() {
      const items = dropdown.querySelectorAll('.search-result-item');
      items.forEach((el, i) => {
        el.classList.toggle('is-focused', i === activeIndex);
        if (i === activeIndex) {
          el.scrollIntoView({ block: 'nearest' });
        }
      });
    }

    function renderDropdown() {
      const rawVal = input.value;
      const normQuery = normalizeVN(rawVal);
      clearBtn.classList.toggle('is-visible', rawVal.length > 0);
      activeIndex = -1;

      const catalog = getSyncedSearchCatalog();

      if (!normQuery) {
        currentMatches = [];
        const tags = ['PC Gaming', 'RTX 4070 Ti', 'AKKO 3098B', 'RAM DDR5', 'Màn hình 4K', 'Aula F87'];
        dropdown.innerHTML = `
          <div class="search-dd-header">
            <span>Từ khóa tìm kiếm nhanh</span>
            <span>Giá &amp; kho cập nhật trực tiếp</span>
          </div>
          <div class="search-quick-tags">
            ${tags.map((t) => `<button type="button" class="search-tag-chip" data-tag="${t}">${t}</button>`).join('')}
          </div>
        `;
        openDropdown();
        return;
      }

      const tokens = normQuery.split(/\s+/).filter(Boolean);
      currentMatches = catalog.filter((item) => {
        const haystack = normalizeVN(`${item.name} ${item.category} ${item.price}`);
        return tokens.every((tk) => haystack.includes(tk));
      });

      if (currentMatches.length === 0) {
        dropdown.innerHTML = `
          <div class="search-empty">
            Không tìm thấy sản phẩm phù hợp với <strong>"${rawVal.replace(/</g, '&lt;')}"</strong>.
          </div>
        `;
        openDropdown();
        return;
      }

      dropdown.innerHTML = `
        <div class="search-dd-header">
          <span>Tìm thấy ${currentMatches.length} sản phẩm</span>
          <span>Nhấn Enter để xem chi tiết</span>
        </div>
        <div class="search-results-list">
          ${currentMatches.map((item) => {
            const outOfStock = Number(item.stock) === 0;
            const stockLabel = outOfStock ? 'Hết hàng' : `Còn ${item.stock} SP`;
            return `
              <a href="product.html?id=${encodeURIComponent(item.id)}" class="search-result-item" data-id="${item.id}" data-name="${item.name.replace(/"/g, '&quot;')}">
                <img src="${item.img}" alt="${item.name.replace(/"/g, '&quot;')}" class="search-result-thumb" onerror="this.onerror=null;this.src='${item.fallback || 'image/pcgaming.jpg'}';" />
                <div class="search-result-info">
                  <div class="search-result-title">${highlightMatch(item.name, rawVal)}</div>
                  <div class="search-result-meta">
                    <span>${item.category || 'Sản phẩm'}</span>
                    <span>·</span>
                    <span class="search-stock-pill ${outOfStock ? 'is-out' : ''}">${stockLabel}</span>
                  </div>
                </div>
                <div class="search-result-price">
                  <span class="search-price-now">${formatVND(item.price)}</span>
                  ${item.oldPrice && item.oldPrice > item.price ? `<span class="search-price-was">${formatVND(item.oldPrice)}</span>` : ''}
                </div>
              </a>
            `;
          }).join('')}
        </div>
      `;
      openDropdown();
    }

    input.addEventListener('focus', renderDropdown);

    input.addEventListener('input', () => {
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(renderDropdown, 100);
    });

    input.addEventListener('keydown', (e) => {
      if (!dropdown.classList.contains('is-open')) return;
      if (e.key === 'ArrowDown') {
        e.preventDefault();
        if (currentMatches.length > 0) {
          activeIndex = (activeIndex + 1) % currentMatches.length;
          updateFocusedItem();
        }
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        if (currentMatches.length > 0) {
          activeIndex = (activeIndex - 1 + currentMatches.length) % currentMatches.length;
          updateFocusedItem();
        }
      } else if (e.key === 'Escape') {
        closeDropdown();
      } else if (e.key === 'Enter' && activeIndex >= 0 && currentMatches[activeIndex]) {
        e.preventDefault();
        const chosen = currentMatches[activeIndex];
        try {
          localStorage.setItem('nthpc_selected_product', JSON.stringify({ id: chosen.id, name: chosen.name }));
        } catch (err) {}
        window.location.href = 'product.html?id=' + encodeURIComponent(chosen.id);
      }
    });

    clearBtn.addEventListener('click', () => {
      input.value = '';
      input.dispatchEvent(new Event('input', { bubbles: true }));
      input.focus();
      renderDropdown();
    });

    dropdown.addEventListener('click', (e) => {
      const chip = e.target.closest('.search-tag-chip');
      if (chip) {
        input.value = chip.dataset.tag || '';
        input.dispatchEvent(new Event('input', { bubbles: true }));
        input.focus();
        renderDropdown();
        return;
      }
      const resItem = e.target.closest('.search-result-item');
      if (resItem) {
        try {
          localStorage.setItem('nthpc_selected_product', JSON.stringify({
            id: resItem.dataset.id,
            name: resItem.dataset.name
          }));
        } catch (err) {}
      }
    });

    form.addEventListener('submit', (e) => {
      e.preventDefault();
      e.stopImmediatePropagation();
      renderDropdown();
      if (currentMatches.length > 0) {
        const target = activeIndex >= 0 ? currentMatches[activeIndex] : currentMatches[0];
        try {
          localStorage.setItem('nthpc_selected_product', JSON.stringify({ id: target.id, name: target.name }));
        } catch (err) {}
        window.location.href = 'product.html?id=' + encodeURIComponent(target.id);
      }
    }, true);

    document.addEventListener('click', (e) => {
      if (!form.contains(e.target)) {
        closeDropdown();
      }
    });

    window.addEventListener('storage', (e) => {
      if (e.key === OVERRIDES_KEY || e.key === STAFF_INV_KEY) {
        applyStaffOverrides();
        if (dropdown.classList.contains('is-open')) {
          renderDropdown();
        }
      }
    });
  }

  document.addEventListener('DOMContentLoaded', () => {
    applyStaffOverrides();
    initSmoothSearchbar();

    const productsGrid = document.querySelector('.products');
    if (productsGrid) {
      const observer = new MutationObserver(() => applyStaffOverrides());
      observer.observe(productsGrid, { childList: true, subtree: true });
    }
  });

  window.addEventListener('pageshow', applyStaffOverrides);
  window.addEventListener('focus', applyStaffOverrides);
})();

/* ==========================================================================
   HỆ THỐNG ĐĂNG NHẬP / ĐĂNG KÝ HỢP NHẤT TOÀN SITE (LƯU ĐẾN KHI ĐĂNG XUẤT)
   ========================================================================== */
(function () {
  const currentPage = window.location.pathname.toLowerCase();
  if (currentPage.includes('admin') || currentPage.includes('staff')) return;

  const CUSTOMERS_KEY = 'nthpc_customers';
  const LEGACY_USERS_KEY = 'nthpc_users';
  const AUTH_KEY = 'nthpc_customer_auth';
  const USER_KEY = 'nthpc_customer_user';
  const LEGACY_SESSION_KEY = 'nthpc_current_user';

  const DEFAULT_CUSTOMERS = [
    {
      id: 'KH01',
      name: 'Nguyễn Văn An',
      email: 'nguyenvanan@gmail.com',
      phone: '0912345678',
      address: 'Số 18 Ngõ 120 Trường Chinh, Đống Đa, Hà Nội',
      pass: '123456',
      active: true
    },
    {
      id: 'KH02',
      name: 'Trần Minh Quân',
      email: 'minhquan.tran@gmail.com',
      phone: '0987654321',
      address: 'Tòa A2 Chung cư Imperia Garden, Thanh Xuân, Hà Nội',
      pass: '123456',
      active: true
    },
    {
      id: 'KH03',
      name: 'Lê Thu Hà',
      email: 'thuhale99@gmail.com',
      phone: '0904112233',
      address: 'Số 45 Đường Nghiêm Xuân Yêm, Hoàng Mai, Hà Nội',
      pass: '123456',
      active: true
    }
  ];

  let pendingRedirect = '';
  let isMandatoryCheckoutGuard = false;

  const getUsers = () => {
    let list = [];
    try {
      const raw = JSON.parse(localStorage.getItem(CUSTOMERS_KEY) || 'null');
      if (Array.isArray(raw) && raw.length) {
        list = raw;
      } else {
        list = [...DEFAULT_CUSTOMERS];
        localStorage.setItem(CUSTOMERS_KEY, JSON.stringify(list));
      }
    } catch {
      list = [...DEFAULT_CUSTOMERS];
    }

    try {
      const legacy = JSON.parse(localStorage.getItem(LEGACY_USERS_KEY) || '[]');
      if (Array.isArray(legacy) && legacy.length) {
        legacy.forEach((u) => {
          const exists = list.some(
            (c) =>
              (u.email && c.email.toLowerCase() === String(u.email).toLowerCase()) ||
              (u.phone && c.phone.replace(/\s+/g, '') === String(u.phone).replace(/\s+/g, ''))
          );
          if (!exists && u.email) {
            list.push({
              id: u.id || 'KH' + String(list.length + 1).padStart(2, '0'),
              name: u.name || 'Khách hàng',
              email: u.email,
              phone: u.phone || '',
              address: u.address || 'Hà Nội',
              pass: u.password || u.pass || '123456',
              active: true
            });
          }
        });
      }
    } catch {}

    return list;
  };

  const saveUsers = (list) => {
    localStorage.setItem(CUSTOMERS_KEY, JSON.stringify(list));
  };

  const getCurrentUser = () => {
    let user = null;
    try {
      user = JSON.parse(
        localStorage.getItem(USER_KEY) ||
        sessionStorage.getItem(USER_KEY) ||
        localStorage.getItem(LEGACY_SESSION_KEY) ||
        'null'
      );
    } catch {
      user = null;
    }

    if (user && (user.name || user.email || user.phone)) {
      const serialized = JSON.stringify(user);
      localStorage.setItem(AUTH_KEY, 'true');
      sessionStorage.setItem(AUTH_KEY, 'true');
      localStorage.setItem(USER_KEY, serialized);
      sessionStorage.setItem(USER_KEY, serialized);
      localStorage.setItem(LEGACY_SESSION_KEY, serialized);
      return user;
    }

    return null;
  };

  const setCurrentUser = (user) => {
    if (user) {
      const serialized = JSON.stringify(user);
      localStorage.setItem(AUTH_KEY, 'true');
      sessionStorage.setItem(AUTH_KEY, 'true');
      localStorage.setItem(USER_KEY, serialized);
      sessionStorage.setItem(USER_KEY, serialized);
      localStorage.setItem(LEGACY_SESSION_KEY, serialized);
    } else {
      localStorage.removeItem(AUTH_KEY);
      sessionStorage.removeItem(AUTH_KEY);
      localStorage.removeItem(USER_KEY);
      sessionStorage.removeItem(USER_KEY);
      localStorage.removeItem(LEGACY_SESSION_KEY);
    }
    syncHeaderAccountUI();
  };

  function authenticateUser(identifier, password) {
    const cleanId = String(identifier || '').trim().toLowerCase();
    const cleanPhone = cleanId.replace(/[\s.-]/g, '');
    const users = getUsers();
    const found = users.find((u) => {
      const uEmail = String(u.email || '').trim().toLowerCase();
      const uPhone = String(u.phone || '').replace(/[\s.-]/g, '');
      const uPass = u.pass || u.password || '';
      return (uEmail === cleanId || (cleanPhone && uPhone === cleanPhone)) && uPass === password;
    });

    if (!found) {
      return { ok: false, message: 'Email/SĐT hoặc mật khẩu không chính xác.' };
    }
    if (found.active === false) {
      return { ok: false, message: 'Tài khoản của bạn hiện đang tạm khóa.' };
    }

    const sessionUser = {
      id: found.id,
      name: found.name,
      email: found.email,
      phone: found.phone,
      address: found.address || ''
    };
    setCurrentUser(sessionUser);
    return { ok: true, user: sessionUser };
  }

  function registerUser({ name, phone, email, password, address = '' }) {
    const cleanEmail = String(email || '').trim().toLowerCase();
    const cleanPhone = String(phone || '').replace(/[\s.-]/g, '');
    const users = getUsers();

    if (users.some((u) => String(u.email || '').toLowerCase() === cleanEmail)) {
      return { ok: false, message: 'Email này đã được đăng ký tài khoản.' };
    }
    if (users.some((u) => String(u.phone || '').replace(/[\s.-]/g, '') === cleanPhone)) {
      return { ok: false, message: 'Số điện thoại này đã được sử dụng.' };
    }

    const newUser = {
      id: 'KH' + String(users.length + 1).padStart(2, '0'),
      name: String(name || '').trim(),
      phone: cleanPhone,
      email: cleanEmail,
      address: String(address || '').trim() || 'Hà Nội',
      pass: String(password),
      active: true
    };
    users.push(newUser);
    saveUsers(users);

    const sessionUser = {
      id: newUser.id,
      name: newUser.name,
      email: newUser.email,
      phone: newUser.phone,
      address: newUser.address
    };
    setCurrentUser(sessionUser);
    return { ok: true, user: sessionUser };
  }

  function getInitials(name) {
    const parts = String(name || '').trim().split(/\s+/);
    return (parts[parts.length - 1] || 'U').charAt(0).toUpperCase();
  }

  function ensureAuthModal() {
    let backdrop = document.getElementById('nth-auth-backdrop');
    if (backdrop) return backdrop;

    backdrop = document.createElement('div');
    backdrop.className = 'nth-auth-backdrop';
    backdrop.id = 'nth-auth-backdrop';
    backdrop.setAttribute('role', 'dialog');
    backdrop.setAttribute('aria-modal', 'true');
    backdrop.innerHTML = `
      <div class="nth-auth-modal">
        <button type="button" class="nth-auth-close" id="nth-auth-close" aria-label="Đóng">✕</button>
        <div class="nth-auth-brand">
          <span class="brand-mark" style="width:28px;height:28px;font-size:13px;">N</span>
          <span>Tài khoản NTH PC</span>
        </div>
        <div class="nth-auth-alert" id="nth-auth-alert" hidden></div>

        <div class="nth-auth-tabs" role="tablist">
          <button type="button" class="nth-auth-tab is-active" data-auth-tab="login">Đăng nhập</button>
          <button type="button" class="nth-auth-tab" data-auth-tab="register">Đăng ký mới</button>
        </div>

        <form class="nth-auth-form" id="nth-login-form" novalidate>
          <div class="nth-auth-global-err" id="nth-login-err"></div>
          <div class="nth-auth-field">
            <label for="nth-login-id">Email hoặc Số điện thoại</label>
            <input type="text" id="nth-login-id" placeholder="VD: nguyenvanan@gmail.com hoặc 0912345678" required />
          </div>
          <div class="nth-auth-field">
            <label for="nth-login-pass">Mật khẩu</label>
            <input type="password" id="nth-login-pass" placeholder="Nhập mật khẩu" required />
          </div>
          <button type="submit" class="nth-auth-submit">Đăng nhập &amp; Tiếp tục</button>
        </form>

        <form class="nth-auth-form" id="nth-register-form" novalidate hidden>
          <div class="nth-auth-global-err" id="nth-reg-err"></div>
          <div class="nth-auth-field">
            <label for="nth-reg-name">Họ và tên</label>
            <input type="text" id="nth-reg-name" placeholder="Nhập họ và tên đầy đủ" required />
          </div>
          <div class="nth-auth-field">
            <label for="nth-reg-phone">Số điện thoại</label>
            <input type="tel" id="nth-reg-phone" placeholder="VD: 0912345678" required />
          </div>
          <div class="nth-auth-field">
            <label for="nth-reg-email">Email</label>
            <input type="email" id="nth-reg-email" placeholder="VD: ten@gmail.com" required />
          </div>
          <div class="nth-auth-field">
            <label for="nth-reg-pass">Mật khẩu (tối thiểu 6 ký tự)</label>
            <input type="password" id="nth-reg-pass" placeholder="Tạo mật khẩu" required />
          </div>
          <div class="nth-auth-field">
            <label for="nth-reg-pass2">Nhập lại mật khẩu</label>
            <input type="password" id="nth-reg-pass2" placeholder="Xác nhận mật khẩu" required />
          </div>
          <button type="submit" class="nth-auth-submit">Tạo tài khoản &amp; Tiếp tục</button>
        </form>
      </div>
    `;
    document.body.appendChild(backdrop);

    const tabs = backdrop.querySelectorAll('.nth-auth-tab');
    const loginForm = backdrop.querySelector('#nth-login-form');
    const regForm = backdrop.querySelector('#nth-register-form');
    const loginErr = backdrop.querySelector('#nth-login-err');
    const regErr = backdrop.querySelector('#nth-reg-err');

    const switchTab = (mode) => {
      tabs.forEach((t) => t.classList.toggle('is-active', t.dataset.authTab === mode));
      loginForm.hidden = mode !== 'login';
      regForm.hidden = mode !== 'register';
      loginErr.classList.remove('is-visible');
      regErr.classList.remove('is-visible');
    };

    tabs.forEach((tab) => {
      tab.addEventListener('click', () => switchTab(tab.dataset.authTab));
    });

    const handleDismiss = () => {
      backdrop.classList.remove('is-open');
      if (isMandatoryCheckoutGuard && !getCurrentUser()) {
        window.location.href = 'cart.html';
      }
    };

    backdrop.querySelector('#nth-auth-close').addEventListener('click', handleDismiss);
    backdrop.addEventListener('click', (e) => {
      if (e.target === backdrop) handleDismiss();
    });
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && backdrop.classList.contains('is-open')) {
        handleDismiss();
      }
    });

    const onAuthSuccess = () => {
      backdrop.classList.remove('is-open');
      isMandatoryCheckoutGuard = false;
      autofillCheckoutForm();
      if (pendingRedirect) {
        const target = pendingRedirect;
        pendingRedirect = '';
        window.location.href = target;
      }
    };

    loginForm.addEventListener('submit', (e) => {
      e.preventDefault();
      loginErr.classList.remove('is-visible');
      const idVal = backdrop.querySelector('#nth-login-id').value.trim();
      const passVal = backdrop.querySelector('#nth-login-pass').value;

      if (!idVal || !passVal) {
        loginErr.textContent = 'Vui lòng nhập đầy đủ tài khoản và mật khẩu.';
        loginErr.classList.add('is-visible');
        return;
      }

      const res = authenticateUser(idVal, passVal);
      if (!res.ok) {
        loginErr.textContent = res.message;
        loginErr.classList.add('is-visible');
        return;
      }
      loginForm.reset();
      onAuthSuccess();
    });

    regForm.addEventListener('submit', (e) => {
      e.preventDefault();
      regErr.classList.remove('is-visible');

      const nameVal = backdrop.querySelector('#nth-reg-name').value.trim();
      const phoneVal = backdrop.querySelector('#nth-reg-phone').value.trim();
      const emailVal = backdrop.querySelector('#nth-reg-email').value.trim();
      const passVal = backdrop.querySelector('#nth-reg-pass').value;
      const pass2Val = backdrop.querySelector('#nth-reg-pass2').value;

      const v = window.NTHValidate;
      if (v && !v.isValidName(nameVal)) {
        regErr.textContent = 'Vui lòng nhập họ và tên hợp lệ (ít nhất 2 ký tự).';
        regErr.classList.add('is-visible');
        return;
      }
      if (v && !v.isValidPhoneVN(phoneVal)) {
        regErr.textContent = 'Số điện thoại không đúng định dạng Việt Nam (10–11 số).';
        regErr.classList.add('is-visible');
        return;
      }
      if (v && !v.isValidEmail(emailVal)) {
        regErr.textContent = 'Email không đúng định dạng (VD: ten@gmail.com).';
        regErr.classList.add('is-visible');
        return;
      }
      if (passVal.length < 6) {
        regErr.textContent = 'Mật khẩu phải có ít nhất 6 ký tự.';
        regErr.classList.add('is-visible');
        return;
      }
      if (passVal !== pass2Val) {
        regErr.textContent = 'Mật khẩu nhập lại không khớp.';
        regErr.classList.add('is-visible');
        return;
      }

      const res = registerUser({ name: nameVal, phone: phoneVal, email: emailVal, password: passVal });
      if (!res.ok) {
        regErr.textContent = res.message;
        regErr.classList.add('is-visible');
        return;
      }
      regForm.reset();
      onAuthSuccess();
    });

    backdrop._switchTab = switchTab;
    return backdrop;
  }

  function openAuthModal({ mode = 'login', notice = '', redirectTo = '', mandatory = false } = {}) {
  window.location.href = mode === 'register' ? 'customer-register.html' : 'customer-login.html';
}

  function syncHeaderAccountUI() {
    const user = getCurrentUser();
    const iconRow = document.querySelector('.site-header .icon-row');

    const drawerLink = document.getElementById('drawer-account-link');
    if (drawerLink) {
      drawerLink.href = user ? 'customer-orders.html' : 'customer-login.html';
      drawerLink.textContent = user ? `👤 Tài khoản: ${user.name}` : '👤 Đăng nhập tài khoản';
    }
    document.querySelectorAll('.utility .links a').forEach((a) => {
      const txt = a.textContent.toLowerCase();
      if (txt.includes('tra cứu') || txt.includes('đơn hàng') || txt.includes('hóa đơn')) {
        a.href = user ? 'customer-orders.html' : 'customer-login.html';
      }
    });

    if (!iconRow) return;

    const cartBtn = iconRow.querySelector('.icon-btn--cart');
    let accountBtn =
      iconRow.querySelector('#header-account-btn') ||
      iconRow.querySelector('[data-nth-account-btn]') ||
      iconRow.querySelector('a[aria-label*="Tài khoản"], a[aria-label*="Đăng nhập"], button[aria-label*="Tài khoản"], button[aria-label*="Đăng nhập"]') ||
      Array.from(iconRow.querySelectorAll('.icon-btn')).find((el) => el !== cartBtn);

    if (!accountBtn) {
      accountBtn = document.createElement('button');
      accountBtn.type = 'button';
      accountBtn.className = 'icon-btn';
      iconRow.insertBefore(accountBtn, cartBtn || null);
    }

    accountBtn.setAttribute('data-nth-account-btn', '1');
    accountBtn.classList.add('nth-auth-trigger');

    let wrap = accountBtn.closest('.nth-auth-wrap');
    if (!wrap) {
      wrap = document.createElement('div');
      wrap.className = 'nth-auth-wrap';
      accountBtn.parentNode.insertBefore(wrap, accountBtn);
      wrap.appendChild(accountBtn);
    }

    let menu = wrap.querySelector('.nth-auth-menu');
    if (!menu) {
      menu = document.createElement('div');
      menu.className = 'nth-auth-menu';
      wrap.appendChild(menu);

      accountBtn.addEventListener('click', (e) => {
        e.preventDefault();
        e.stopPropagation();
        const activeUser = getCurrentUser();
        if (!activeUser) {
          openAuthModal({ mode: 'login' });
        } else {
          menu.classList.toggle('is-open');
        }
      });

      document.addEventListener('click', (e) => {
        if (!wrap.contains(e.target)) {
          menu.classList.remove('is-open');
        }
      });
    }

    if (user) {
      const shortName = user.name.split(/\s+/).slice(-2).join(' ');
      accountBtn.classList.add('is-logged-in');
      accountBtn.setAttribute('title', `Tài khoản: ${user.name}`);
      if (accountBtn.tagName === 'A') {
        accountBtn.setAttribute('href', 'customer-orders.html');
      }
      accountBtn.innerHTML = `
        <span class="nth-auth-avatar">${getInitials(user.name)}</span>
        <span class="nth-auth-username" id="header-account-label">${shortName}</span>
      `;
      menu.innerHTML = `
        <div class="nth-auth-menu-head">
          <strong>${user.name}</strong>
          <span>${user.email}${user.phone ? ' · ' + user.phone : ''}</span>
        </div>
        <a href="customer-orders.html" class="nth-auth-menu-item">Lịch sử &amp; Hóa đơn của tôi <span>→</span></a>
        <a href="cart.html" class="nth-auth-menu-item">Giỏ hàng của tôi <span>→</span></a>
        <button type="button" class="nth-auth-menu-item nth-auth-menu-item--logout" id="nth-auth-logout-btn">Đăng xuất</button>
      `;
      menu.querySelector('#nth-auth-logout-btn').addEventListener('click', () => {
        menu.classList.remove('is-open');
        setCurrentUser(null);
        if (window.location.pathname.toLowerCase().includes('checkout')) {
          window.location.href = 'cart.html';
        }
      });
    } else {
      accountBtn.classList.remove('is-logged-in');
      accountBtn.setAttribute('title', 'Đăng nhập / Đăng ký');
      if (accountBtn.tagName === 'A') {
        accountBtn.setAttribute('href', 'customer-login.html');
      }
      accountBtn.innerHTML = `
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
          <circle cx="12" cy="7" r="4"/>
        </svg>
      `;
      menu.classList.remove('is-open');
      menu.innerHTML = '';
    }
  }

  function autofillCheckoutForm() {
    if (!window.location.pathname.toLowerCase().includes('checkout')) return;
    const user = getCurrentUser();
    if (!user) return;

    const form = document.querySelector('main form') || document.querySelector('form');
    if (!form) return;

    const nameInput = document.getElementById('cus-name') || form.querySelector('input[type="text"]');
    const phoneInput = document.getElementById('cus-phone') || form.querySelector('input[type="tel"]');
    const emailInput = document.getElementById('cus-email') || form.querySelector('input[type="email"]');
    const addrInput = document.getElementById('cus-address');

    if (nameInput && !nameInput.value.trim()) nameInput.value = user.name || '';
    if (phoneInput && !phoneInput.value.trim()) phoneInput.value = user.phone || '';
    if (emailInput && !emailInput.value.trim()) emailInput.value = user.email || '';
    if (addrInput && !addrInput.value.trim() && user.address) addrInput.value = user.address;
  }

  // Chỉ chặn khi CHƯA đăng nhập
  document.addEventListener('click', (e) => {
    if (getCurrentUser()) return;

    const link = e.target.closest('a');
    if (link) {
      const href = (link.getAttribute('href') || '').toLowerCase();
      if (href.includes('checkout.html')) {
        e.preventDefault();
        e.stopPropagation();
        openAuthModal({
          mode: 'login',
          notice: 'Vui lòng đăng nhập hoặc đăng ký tài khoản để mua hàng từ giỏ hàng của bạn.',
          redirectTo: 'checkout.html'
        });
        return;
      }
    }

    const btn = e.target.closest('button');
    if (btn && btn.closest('.cart-summary') && !btn.closest('.promo-input')) {
      const txt = btn.textContent.toLowerCase();
      if (txt.includes('thanh toán') || txt.includes('mua') || txt.includes('đặt hàng')) {
        e.preventDefault();
        e.stopPropagation();
        openAuthModal({
          mode: 'login',
          notice: 'Vui lòng đăng nhập hoặc đăng ký tài khoản để mua hàng từ giỏ hàng của bạn.',
          redirectTo: 'checkout.html'
        });
      }
    }
  }, true);

  window.NTHAuth = {
    getUser: getCurrentUser,
    isLoggedIn: () => Boolean(getCurrentUser()),
    openModal: (mode = 'login') => openAuthModal({ mode }),
    logout: () => setCurrentUser(null)
  };
  window.getNTHCustomer = getCurrentUser;

  window.addEventListener('storage', (e) => {
    if (e.key === AUTH_KEY || e.key === USER_KEY || e.key === LEGACY_SESSION_KEY) {
      syncHeaderAccountUI();
    }
  });

  document.addEventListener('DOMContentLoaded', () => {
    syncHeaderAccountUI();

    if (window.location.pathname.toLowerCase().includes('checkout')) {
      if (!getCurrentUser()) {
        openAuthModal({
          mode: 'login',
          notice: 'Bạn cần đăng nhập hoặc đăng ký tài khoản để tiến hành thanh toán đơn hàng.',
          mandatory: true
        });
      } else {
        autofillCheckoutForm();
      }
    }
  });
})();