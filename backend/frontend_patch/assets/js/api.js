/* NTH PC — client gọi backend Django. Chép file này vào frontend/assets/js/api.js
   rồi thêm <script src="assets/js/api.js"></script> TRƯỚC main.js ở các trang cần dùng.

   - Chạy qua Django (http://127.0.0.1:8000/)  => gọi cùng origin: /api
   - Chạy frontend ở nơi khác (Live Server...) => gọi http://127.0.0.1:8000/api
   Có thể ép bằng:  window.NTH_API_BASE = 'http://host:port/api'  (đặt trước khi nạp api.js)
*/
(function () {
  const BASE = window.NTH_API_BASE || (location.port === '8000' ? '/api' : 'http://127.0.0.1:8000/api');
  const TOKEN_KEY = 'nthpc_token';

  const getToken = () => sessionStorage.getItem(TOKEN_KEY) || '';

  async function request(method, path, body) {
    const headers = { Accept: 'application/json' };
    const token = getToken();
    if (token) headers.Authorization = 'Bearer ' + token;
    if (body !== undefined) headers['Content-Type'] = 'application/json';
    let res;
    try {
      res = await fetch(BASE + path, { method, headers, body: body !== undefined ? JSON.stringify(body) : undefined });
    } catch (e) {
      throw Object.assign(new Error('Không kết nối được máy chủ. Hãy chạy: python manage.py runserver'), { status: 0 });
    }
    let data = {};
    try { data = await res.json(); } catch (e) { /* thân rỗng */ }
    if (!res.ok) {
      if (res.status === 401 && token) clearSession(); // token hết hạn / tài khoản bị khóa
      throw Object.assign(new Error(data.error || 'Có lỗi xảy ra'), { status: res.status, code: data.code, fields: data.fields || {}, data });
    }
    return data;
  }

  const qs = (params) => {
    const p = new URLSearchParams();
    Object.entries(params || {}).forEach(([k, v]) => { if (v !== undefined && v !== null && v !== '') p.set(k, Array.isArray(v) ? v.join(',') : v); });
    const s = p.toString();
    return s ? '?' + s : '';
  };

  // Giữ nguyên các khóa sessionStorage mà frontend hiện tại đang dùng để các trang cũ vẫn hoạt động.
  function saveSession(data, portal) {
    sessionStorage.setItem(TOKEN_KEY, data.token);
    const u = data.user;
    if (portal === 'customer') {
      sessionStorage.setItem('nthpc_customer_auth', 'true');
      sessionStorage.setItem('nthpc_customer_user', JSON.stringify({ id: u.id, name: u.name, email: u.email, phone: u.phone, address: u.address }));
    } else {
      sessionStorage.setItem('nthpc_admin_auth', 'true');
      sessionStorage.setItem('nthpc_role', portal);
      sessionStorage.setItem('nthpc_user_name', u.name);
    }
  }

  function clearSession() {
    ['nthpc_token', 'nthpc_customer_auth', 'nthpc_customer_user', 'nthpc_admin_auth', 'nthpc_role', 'nthpc_user_name']
      .forEach((k) => sessionStorage.removeItem(k));
  }

  const enc = encodeURIComponent;

  window.NTHApi = {
    base: BASE,
    request,
    getToken,
    clearSession,

    // --- Xác thực ---
    async login(portal, account, password) { // portal: 'customer' | 'staff' | 'admin'
      const data = await request('POST', '/auth/login', { role: portal, account, password });
      saveSession(data, portal);
      return data.user;
    },
    async register(form) { // {name,email,phone,address,password,confirmPassword}
      const data = await request('POST', '/auth/register', form);
      saveSession(data, 'customer');
      return data.user;
    },
    me: () => request('GET', '/auth/me').then((d) => d.user),
    async updateProfile(patch) {
      const user = (await request('PUT', '/auth/me', patch)).user;
      sessionStorage.setItem('nthpc_customer_user', JSON.stringify({ id: user.id, name: user.name, email: user.email, phone: user.phone, address: user.address }));
      return user;
    },
    logout() { clearSession(); },

    // --- Danh mục & sản phẩm ---
    categories: () => request('GET', '/categories'),
    products: (params) => request('GET', '/products' + qs(params)),        // q, group, category, brand, min_price, sort, page...
    product: (slug) => request('GET', '/products/' + enc(slug)),
    related: (slug) => request('GET', '/products/' + enc(slug) + '/related'),
    reviews: (slug) => request('GET', '/products/' + enc(slug) + '/reviews'),
    addReview: (slug, rating, comment) => request('POST', '/products/' + enc(slug) + '/reviews', { rating, comment }),

    // --- Giỏ hàng / đặt hàng (giỏ vẫn lưu localStorage; server chỉ tính tiền & ghi đơn) ---
    quote: (items, voucher) => request('POST', '/cart/quote', { items, voucher }),
    validateVoucher: (code, subtotal) => request('POST', '/vouchers/validate', { code, subtotal }),
    createOrder: (payload) => request('POST', '/orders', payload),           // {recipient:{name,phone,email,district,address}, payment, voucher, items:[{id,qty}]}
    myOrders: (params) => request('GET', '/me/orders' + qs(params)),
    myOrder: (code) => request('GET', '/me/orders/' + enc(code)),
    cancelOrder: (code) => request('POST', '/me/orders/' + enc(code) + '/cancel'),
    myWarranty: () => request('GET', '/me/warranty'),
    lookupWarranty: (serial) => request('GET', '/warranty/lookup' + qs({ serial })),

    // --- Build PC ---
    buildComponents: (type) => request('GET', '/build-pc/components' + qs({ type })),
    buildCheck: (items) => request('POST', '/build-pc/check', { items }),
    buildSave: (name, items) => request('POST', '/build-pc', { name, items }),

    // --- Liên hệ ---
    sendTicket: (form) => request('POST', '/support-tickets', form),         // {name,phone,email,type,message}

    // --- Nhân viên / Admin: dùng request() trực tiếp, ví dụ ---
    //   NTHApi.request('GET', '/manage/orders')
    //   NTHApi.request('PATCH', '/manage/orders/' + encodeURIComponent('#NTH202689') + '/status', { status: 'Đang giao' })
    //   NTHApi.request('PATCH', '/manage/products/pc-gaming-nth01/stock', { stock: 20 })
  };
})();
