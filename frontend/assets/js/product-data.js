const NTH_PRODUCTS = {
  // ===== LINH KIỆN PC =====
  "vga-rtx4070ti": {
    id: "vga-rtx4070ti",
    category: "Linh kiện PC · Card đồ họa (VGA)",
    breadcrumbParent: { name: "Linh kiện PC", url: "linh-kien.html" },
    name: "VGA ASUS ROG Strix GeForce RTX 4070 Ti 12GB GDDR6X",
    stock: "Sẵn hàng · 8 chiếc",
    rating: "4.9 / 5 · 64 đánh giá",
    price: 24590000,
    oldPrice: 26990000,
    saveText: "Tiết kiệm 9%",
    img: "https://images.unsplash.com/photo-1591488320449-011701bb6704?auto=format&fit=crop&w=900&q=80",
    fallbackImg: "image/vga.jpg",
    gallery: [
      "https://images.unsplash.com/photo-1591488320449-011701bb6704?auto=format&fit=crop&w=900&q=80",
      "https://images.unsplash.com/photo-1587202372775-e229f172b9d7?auto=format&fit=crop&w=900&q=80"
    ],
    desc: "Card đồ họa cao cấp kiến trúc NVIDIA Ada Lovelace với hệ thống tản nhiệt 3 quạt Axial-tech hầm hố, hỗ trợ Ray Tracing thế hệ 3 và DLSS 3 chiến mượt mọi tựa game 2K/4K.",
    options: [
      {
        label: "Phiên bản",
        choices: [
          { text: "Bản Tiêu chuẩn (OC Edition)", extra: 0, active: true },
          { text: "Bản White Edition (Màu trắng)", extra: 900000 }
        ]
      },
      {
        label: "Gói bảo hành",
        choices: [
          { text: "Bảo hành chính hãng 36 tháng", extra: 0, active: true },
          { text: "Bảo hành 1 đổi 1 VIP 36 tháng", extra: 650000 }
        ]
      }
    ],
    specs: [
      ["Nhân đồ họa (GPU)", "NVIDIA GeForce RTX 4070 Ti"],
      ["Dung lượng VRAM", "12GB GDDR6X"],
      ["Giao tiếp bộ nhớ", "192-bit"],
      ["Xung nhịp Boost", "2790 MHz (OC Mode)"],
      ["Cổng xuất hình", "2 x HDMI 2.1a, 3 x DisplayPort 1.4a"],
      ["Nguồn đề xuất", "750W trở lên (Chuẩn PCIe 5.0)"]
    ]
  },

  "cpu-i5-14600k": {
    id: "cpu-i5-14600k",
    category: "Linh kiện PC · Vi xử lý (CPU)",
    breadcrumbParent: { name: "Linh kiện PC", url: "linh-kien.html" },
    name: "CPU Intel Core i5-14600K (Up to 5.3GHz, 14 Nhân 20 Luồng)",
    stock: "Sẵn hàng · 22 chiếc",
    rating: "5.0 / 5 · 91 đánh giá",
    price: 8290000,
    oldPrice: 8990000,
    saveText: "Tiết kiệm 8%",
    img: "https://images.unsplash.com/photo-1591799264318-7e6ef8ddb7ea?auto=format&fit=crop&w=900&q=80",
    fallbackImg: "image/cpu.jpg",
    gallery: [
      "https://images.unsplash.com/photo-1591799264318-7e6ef8ddb7ea?auto=format&fit=crop&w=900&q=80",
      "https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=900&q=80"
    ],
    desc: "Vi xử lý Intel Core thế hệ 14 Raptor Lake Refresh với 6 nhân P-Core hiệu năng cao và 8 nhân E-Core tiết kiệm điện, cân bằng hoàn hảo giữa Gaming và Render đồ họa.",
    options: [
      {
        label: "Quy cách đóng gói",
        choices: [
          { text: "Hàng Box Chính Hãng", extra: 0, active: true },
          { text: "Hàng Tray (Bảo hành 36T)", extra: -550000 }
        ]
      }
    ],
    specs: [
      ["Socket", "FCLGA1700"],
      ["Số nhân / Số luồng", "14 nhân (6P + 8E) / 20 luồng"],
      ["Xung nhịp tối đa", "5.3 GHz"],
      ["Bộ nhớ đệm (Cache)", "24MB Intel Smart Cache"],
      ["Hỗ trợ RAM", "DDR4 3200MHz / DDR5 5600MHz"],
      ["Đồ họa tích hợp", "Intel UHD Graphics 770"]
    ]
  },

  "cpu-r7-7800x3d": {
    id: "cpu-r7-7800x3d",
    category: "Linh kiện PC · Vi xử lý (CPU)",
    breadcrumbParent: { name: "Linh kiện PC", url: "linh-kien.html" },
    name: "CPU AMD Ryzen 7 7800X3D (Up to 5.0GHz, 8 Nhân 16 Luồng, 96MB Cache)",
    stock: "Sẵn hàng · 11 chiếc",
    rating: "5.0 / 5 · 142 đánh giá",
    price: 10490000,
    oldPrice: 11500000,
    saveText: "Tiết kiệm 9%",
    img: "https://images.unsplash.com/photo-1555617981-dac3880eac6e?auto=format&fit=crop&w=900&q=80",
    fallbackImg: "image/cpu.jpg",
    gallery: [
      "https://images.unsplash.com/photo-1555617981-dac3880eac6e?auto=format&fit=crop&w=900&q=80"
    ],
    desc: "Vi xử lý chuyên game đỉnh cao trang bị công nghệ 3D V-Cache dung lượng lớn 96MB L3, tối ưu FPS vượt trội cho các tựa game eSports và thế giới mở.",
    options: [
      {
        label: "Quy cách đóng gói",
        choices: [
          { text: "Hàng Box Chính Hãng", extra: 0, active: true },
          { text: "Combo kèm Mainboard B650 (-300k)", extra: -300000 }
        ]
      }
    ],
    specs: [
      ["Socket", "AM5"],
      ["Số nhân / Số luồng", "8 nhân / 16 luồng"],
      ["Xung nhịp Boost", "Lên đến 5.0 GHz"],
      ["Bộ nhớ đệm L3", "96MB (Công nghệ AMD 3D V-Cache)"],
      ["Hỗ trợ RAM", "DDR5 (Dual Channel)"],
      ["TDP mặc định", "120W"]
    ]
  },

  "main-b760m": {
    id: "main-b760m",
    category: "Linh kiện PC · Bo mạch chủ (Mainboard)",
    breadcrumbParent: { name: "Linh kiện PC", url: "linh-kien.html" },
    name: "Mainboard ASUS TUF GAMING B760M-PLUS WIFI D4",
    stock: "Sẵn hàng · 19 chiếc",
    rating: "4.8 / 5 · 53 đánh giá",
    price: 3890000,
    oldPrice: 4390000,
    saveText: "Tiết kiệm 11%",
    img: "https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=900&q=80",
    fallbackImg: "image/mainboard.jpg",
    gallery: [
      "https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=900&q=80"
    ],
    desc: "Bo mạch chủ chuẩn quân đội bền bỉ với dàn VRM 12+1 DrMOS, tích hợp sẵn Wi-Fi 6, LAN 2.5Gb và 2 khe M.2 PCIe 4.0 tốc độ cao.",
    options: [
      {
        label: "Chuẩn RAM hỗ trợ",
        choices: [
          { text: "Phiên bản DDR4", extra: 0, active: true },
          { text: "Phiên bản DDR5", extra: 300000 }
        ]
      }
    ],
    specs: [
      ["Chipset", "Intel B760"],
      ["Socket hỗ trợ", "LGA 1700 (Intel Gen 12, 13, 14)"],
      ["Kích thước", "Micro-ATX (m-ATX)"],
      ["Khe cắm RAM", "4 khe DDR4, tối đa 128GB (5333MHz OC)"],
      ["Lưu trữ", "2 x M.2 PCIe 4.0 x4, 4 x SATA 6Gb/s"],
      ["Kết nối không dây", "Wi-Fi 6 + Bluetooth 5.2"]
    ]
  },

  "ram-kingston-ddr5": {
    id: "ram-kingston-ddr5",
    category: "Linh kiện PC · Bộ nhớ trong (RAM)",
    breadcrumbParent: { name: "Linh kiện PC", url: "linh-kien.html" },
    name: "RAM Kingston Fury Beast 16GB (2x8GB) DDR5 5200MHz",
    stock: "Sẵn hàng · 34 bộ",
    rating: "4.9 / 5 · 77 đánh giá",
    price: 1590000,
    oldPrice: 1850000,
    saveText: "Tiết kiệm 14%",
    img: "https://images.unsplash.com/photo-1562976540-1502c2145186?auto=format&fit=crop&w=900&q=80",
    fallbackImg: "image/ram.jpg",
    gallery: [
      "https://images.unsplash.com/photo-1562976540-1502c2145186?auto=format&fit=crop&w=900&q=80"
    ],
    desc: "Bộ nhớ DDR5 hiệu năng cao trang bị tản nhiệt nhôm thiết kế góc cạnh cùng công nghệ On-Die ECC tự sửa lỗi ổn định.",
    options: [
      {
        label: "Dung lượng Kit",
        choices: [
          { text: "16GB (2x8GB) 5200MHz", extra: 0, active: true },
          { text: "32GB (2x16GB) 5600MHz", extra: 1300000 }
        ]
      },
      {
        label: "Phiên bản LED",
        choices: [
          { text: "Không LED (Tản đen)", extra: 0, active: true },
          { text: "Fury Beast RGB", extra: 250000 }
        ]
      }
    ],
    specs: [
      ["Chuẩn RAM", "DDR5"],
      ["Dung lượng", "16GB (2 thanh 8GB)"],
      ["Tốc độ Bus", "5200MHz"],
      ["Độ trễ (CAS Latency)", "CL40"],
      ["Điện áp", "1.25V"],
      ["Hỗ trợ ép xung", "Intel XMP 3.0"]
    ]
  },

  "ssd-samsung-980pro": {
    id: "ssd-samsung-980pro",
    category: "Linh kiện PC · Ổ cứng SSD",
    breadcrumbParent: { name: "Linh kiện PC", url: "linh-kien.html" },
    name: "Ổ cứng SSD Samsung 980 PRO 1TB PCIe NVMe 4.0",
    stock: "Sẵn hàng · 45 chiếc",
    rating: "5.0 / 5 · 189 đánh giá",
    price: 2590000,
    oldPrice: 2990000,
    saveText: "Tiết kiệm 13%",
    img: "https://images.unsplash.com/photo-1597872200969-2b65d56bd16b?auto=format&fit=crop&w=900&q=80",
    fallbackImg: "image/ssd.jpg",
    gallery: [
      "https://images.unsplash.com/photo-1597872200969-2b65d56bd16b?auto=format&fit=crop&w=900&q=80"
    ],
    desc: "Ổ cứng SSD PCIe 4.0 tốc độ đọc tuần tự lên tới 7.000 MB/s, rút ngắn tối đa thời gian khởi động Windows, load game và truyền tải file 4K.",
    options: [
      {
        label: "Dung lượng lưu trữ",
        choices: [
          { text: "500GB NVMe", extra: -800000 },
          { text: "1TB NVMe", extra: 0, active: true },
          { text: "2TB NVMe", extra: 2100000 }
        ]
      }
    ],
    specs: [
      ["Chuẩn giao tiếp", "PCIe Gen 4.0 x4, NVMe 1.3c"],
      ["Kích thước", "M.2 2280"],
      ["Tốc độ đọc tuần tự", "Lên đến 7.000 MB/s"],
      ["Tốc độ ghi tuần tự", "Lên đến 5.000 MB/s"],
      ["Bộ nhớ đệm", "Samsung 1GB Low Power DDR4 SDRAM"],
      ["Độ bền (TBW)", "600 TBW · Bảo hành 60 tháng"]
    ]
  },

  "cooler-corsair-aio": {
    id: "cooler-corsair-aio",
    category: "Linh kiện PC · Tản nhiệt PC",
    breadcrumbParent: { name: "Linh kiện PC", url: "linh-kien.html" },
    name: "Tản nhiệt nước AIO Corsair iCUE H100i RGB ELITE",
    stock: "Sẵn hàng · 14 bộ",
    rating: "4.9 / 5 · 41 đánh giá",
    price: 3290000,
    oldPrice: 3690000,
    saveText: "Tiết kiệm 11%",
    img: "https://images.unsplash.com/photo-1587202372634-32705e3bf49c?auto=format&fit=crop&w=900&q=80",
    fallbackImg: "image/cooler.jpg",
    gallery: [
      "https://images.unsplash.com/photo-1587202372634-32705e3bf49c?auto=format&fit=crop&w=900&q=80"
    ],
    desc: "Hệ thống tản nhiệt nước All-In-One Radiator 240mm với 16 bóng LED ARGB trên đầu bơm và 2 quạt AF ELITE êm ái, giữ nhiệt độ CPU luôn mát mẻ.",
    options: [
      {
        label: "Kích thước Radiator",
        choices: [
          { text: "240mm (2 Fan)", extra: 0, active: true },
          { text: "360mm (3 Fan)", extra: 850000 }
        ]
      }
    ],
    specs: [
      ["Kích thước Radiator", "277mm x 120mm x 27mm (Nhôm)"],
      ["Quạt đi kèm", "2 x CORSAIR AF120 ELITE (400 - 1850 RPM)"],
      ["Socket Intel hỗ trợ", "LGA 1700, 1200, 115x, 2066"],
      ["Socket AMD hỗ trợ", "AM5, AM4, sTRX4"],
      ["Phần mềm điều khiển", "CORSAIR iCUE"]
    ]
  },

  "psu-msi-750w": {
    id: "psu-msi-750w",
    category: "Linh kiện PC · Nguồn máy tính (PSU)",
    breadcrumbParent: { name: "Linh kiện PC", url: "linh-kien.html" },
    name: "Nguồn máy tính MSI MAG A750GL PCIE5 750W 80 Plus Gold Full Modular",
    stock: "Sẵn hàng · 26 chiếc",
    rating: "4.9 / 5 · 58 đánh giá",
    price: 2490000,
    oldPrice: 2790000,
    saveText: "Tiết kiệm 11%",
    img: "https://images.unsplash.com/photo-1587202372775-e229f172b9d7?auto=format&fit=crop&w=900&q=80",
    fallbackImg: "image/psu.jpg",
    gallery: [
      "https://images.unsplash.com/photo-1587202372775-e229f172b9d7?auto=format&fit=crop&w=900&q=80"
    ],
    desc: "Bộ nguồn chuẩn ATX 3.0 & PCIe 5.0 sẵn sàng cáp 16-pin (12VHPWR) cho dòng card RTX 40 Series, thiết kế dây rời 100% gọn gàng.",
    options: [
      {
        label: "Công suất",
        choices: [
          { text: "750W Gold", extra: 0, active: true },
          { text: "850W Gold", extra: 450000 }
        ]
      }
    ],
    specs: [
      ["Công suất thực", "750W"],
      ["Chứng nhận hiệu suất", "80 PLUS Gold (Hiệu suất lên tới 90%)"],
      ["Chuẩn kết nối", "ATX 3.0, hỗ trợ PCIe 5.0 (12VHPWR)"],
      ["Loại dây cáp", "Full Modular (Cáp dẹt rời 100%)"],
      ["Quạt làm mát", "120mm Fluid Dynamic Bearing (FDB)"]
    ]
  }
};

document.addEventListener("DOMContentLoaded", () => {                             
  document.addEventListener("click", (e) => {
    const link = e.target.closest("a");
    if (!link) return;

    const href = link.getAttribute("href") || "";
    if (!href.includes("product.html")) return;

    const card = link.closest(".product-card, .cats-product-item, .bento-card");
    if (!card) return;

    // Lấy ID nếu link đã có ?id=... hoặc từ data-product-id
    let productId = card.getAttribute("data-product-id") || "";
    if (!productId && href.includes("id=")) {
      productId = new URLSearchParams(href.split("?")[1]).get("id") || "";
    }

    const nameEl = card.querySelector(".name, .cats-product-name, h2, h3");
    const imgEl = card.querySelector("img");
    const nowEl = card.querySelector(".now, .cats-product-price");
    const wasEl = card.querySelector(".was, .cats-product-was");
    const stockEl = card.querySelector(".stock, .cats-product-stock");

    const titleText = nameEl ? nameEl.innerText.trim() : "Sản phẩm NTH PC";
    const imgSrc = imgEl ? imgEl.getAttribute("src") : "image/pcgaming.jpg";
    const rawPrice = nowEl ? parseInt(nowEl.innerText.replace(/\D/g, "")) || 14990000 : 14990000;
    const rawOldPrice = wasEl ? parseInt(wasEl.innerText.replace(/\D/g, "")) || 0 : 0;
    const stockText = stockEl ? stockEl.innerText.trim() : "Sẵn hàng";

    if (!productId) {
      const matched = Object.values(NTH_PRODUCTS).find(
        (item) => item.name.toLowerCase() === titleText.toLowerCase()
      );
      if (matched) productId = matched.id;
    }

    sessionStorage.setItem(
      "nth_selected_product",
      JSON.stringify({
        id: productId,
        name: titleText,
        img: imgSrc,
        price: rawPrice,
        oldPrice: rawOldPrice,
        stock: stockText
      })
    );

    if (productId && !href.includes("id=")) {
      e.preventDefault();
      window.location.href = `product.html?id=${encodeURIComponent(productId)}`;
    }
  });
});