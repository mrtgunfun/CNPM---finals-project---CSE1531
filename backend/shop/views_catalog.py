"""Danh mục, sản phẩm, đánh giá (FR-G01, G02, G03)."""
from decimal import Decimal

from django.db import transaction
from django.db.models import Q

from .api import ApiError, endpoint, paginate, require, respond, to_int
from .models import Category, Order, OrderItem, Product, Review
from .serializers import product_brief, product_detail

USAGE_TO_CATEGORY = {"gaming": "pc-gaming", "office": "pc-office", "creator": "pc-workstation"}
CPU_KEYWORDS = {"i3": "i3", "i5": "i5", "i7": "i7", "i9": "i9", "r5": "Ryzen 5", "r7": "Ryzen 7"}
VGA_KEYWORDS = {"rtx3060": ["RTX 3060"], "rtx4060": ["RTX 4060"], "rtx4070": ["RTX 4070"], "high": ["RTX 4080", "RTX 4090", " RX "]}


def _csv(value):
    return [x.strip() for x in str(value or "").split(",") if x.strip()]


@endpoint(("GET",))
def categories(request):
    cats = list(Category.objects.all().order_by("category_id"))
    counts = {}
    for cid in Product.objects.filter(is_active=True).values_list("category_id", flat=True):
        counts[cid] = counts.get(cid, 0) + 1
    by_parent = {}
    for c in cats:
        by_parent.setdefault(c.parent_id, []).append(c)

    def node(c):
        kids = [node(k) for k in by_parent.get(c.category_id, [])]
        return {
            "id": c.category_id, "code": c.category_code, "name": c.name, "description": c.description,
            "productCount": counts.get(c.category_id, 0) + sum(k["productCount"] for k in kids), "children": kids,
        }

    return respond({"categories": [node(c) for c in by_parent.get(None, [])]})


def filter_products(params, base=None):
    qs = base if base is not None else Product.objects.filter(is_active=True)
    qs = qs.select_related("category")

    for token in str(params.get("q") or "").split():
        qs = qs.filter(
            Q(name__icontains=token) | Q(product_code__icontains=token) | Q(slug__icontains=token)
            | Q(short_specs__icontains=token) | Q(category__name__icontains=token)
        )

    cat = params.get("category")
    if cat:
        qs = qs.filter(Q(category__category_code=cat) | Q(category__parent__category_code=cat))
    types = _csv(params.get("type"))
    if types:
        qs = qs.filter(component_type__in=types)
    group = params.get("group")  # pc | linh-kien | gear
    if group == "pc":
        qs = qs.filter(component_type="PC")
    elif group == "gear":
        qs = qs.filter(component_type__in=["Monitor", "Gear"])
    elif group == "linh-kien":
        qs = qs.exclude(component_type__in=["PC", "Monitor", "Gear"])

    brands = _csv(params.get("brand"))
    if brands:
        cond = Q()
        for b in brands:
            cond |= Q(name__icontains=b)
        qs = qs.filter(cond)

    for key, field in (("min_price", "price__gte"), ("max_price", "price__lte")):
        if params.get(key):
            qs = qs.filter(**{field: Decimal(str(to_int(params.get(key), key, 0)))})
    if params.get("in_stock") in ("1", "true"):
        qs = qs.filter(stock_quantity__gt=0)

    usages = [USAGE_TO_CATEGORY[u] for u in _csv(params.get("usage")) if u in USAGE_TO_CATEGORY]
    if usages:
        qs = qs.filter(category__category_code__in=usages)
    cpus = [CPU_KEYWORDS[c] for c in _csv(params.get("cpu")) if c in CPU_KEYWORDS]
    if cpus:
        cond = Q()
        for kw in cpus:
            cond |= Q(name__icontains=kw)
        qs = qs.filter(cond)
    vgas = _csv(params.get("vga"))
    if vgas:
        cond = Q()
        for v in vgas:
            if v == "onboard":
                cond |= ~Q(name__icontains="RTX") & ~Q(name__icontains=" RX ")
            for kw in VGA_KEYWORDS.get(v, []):
                cond |= Q(name__icontains=kw)
        qs = qs.filter(cond)

    sort = params.get("sort") or "popular"
    order = {
        "popular": ("-review_count", "-product_id"),
        "price_asc": ("price", "product_id"),
        "price_desc": ("-price", "product_id"),
        "newest": ("-created_at", "-product_id"),
        "rating": ("-rating_avg", "-review_count"),
    }.get(sort, ("-review_count",))
    return qs.order_by(*order)


@endpoint(("GET",))
def products(request):
    rows, meta = paginate(request, filter_products(request.GET), default_size=12, max_size=100)
    return respond({"items": [product_brief(p) for p in rows], **meta})


def get_product_or_404(slug, active_only=True):
    qs = Product.objects.select_related("category")
    if active_only:
        qs = qs.filter(is_active=True)
    p = qs.filter(slug=slug).first() or (qs.filter(product_id=int(slug)).first() if str(slug).isdigit() else None)
    if not p:
        raise ApiError("Không tìm thấy sản phẩm.", 404, "not_found")
    return p


@endpoint(("GET",))
def product(request, slug):
    return respond(product_detail(get_product_or_404(slug)))


@endpoint(("GET",))
def related(request, slug):
    p = get_product_or_404(slug)
    qs = Product.objects.filter(is_active=True, component_type=p.component_type).exclude(pk=p.pk).select_related("category")
    if p.category_id:
        same = qs.filter(category_id=p.category_id)
        if same.exists():
            qs = same
    limit = min(12, to_int(request.GET.get("limit"), "limit", 1, 4))
    return respond({"items": [product_brief(x) for x in qs.order_by("-review_count")[:limit]]})


# ---------- Đánh giá ----------
@endpoint(("GET", "POST"), optional_auth=True)
def reviews(request, slug):
    p = get_product_or_404(slug)
    if request.method == "GET":
        rows = Review.objects.filter(product=p).select_related("user").order_by("-created_at")[:50]
        return respond({
            "rating": float(p.rating_avg) if p.rating_avg is not None else None,
            "count": p.review_count,
            "items": [{"user": r.user.full_name, "rating": r.rating, "comment": r.comment,
                       "createdAt": r.created_at.isoformat(sep=" ", timespec="seconds")} for r in rows],
        })

    user = request.account
    if not user or user.role != "Customer":
        raise ApiError("Vui lòng đăng nhập tài khoản khách hàng để đánh giá.", 401, "unauthorized")
    rating = to_int(request.data.get("rating"), "rating", 1)
    require(1 <= rating <= 5, "rating", "Số sao phải từ 1 đến 5.")
    comment = str(request.data.get("comment") or "").strip()[:1000]
    bought = OrderItem.objects.filter(order__user=user, order__status="Completed", product=p).exists()
    if not bought:
        raise ApiError("Bạn chỉ có thể đánh giá sản phẩm đã mua và đã hoàn thành đơn hàng.", 403, "not_purchased")

    with transaction.atomic():
        p = Product.objects.select_for_update().get(pk=p.pk)
        old_avg, count = Decimal(p.rating_avg or 0), p.review_count
        existing = Review.objects.filter(product=p, user=user).first()
        if existing:
            total = old_avg * count - existing.rating + rating
            existing.rating, existing.comment = rating, comment
            existing.save(update_fields=["rating", "comment"])
        else:
            total, count = old_avg * count + rating, count + 1
            Review.objects.create(product=p, user=user, rating=rating, comment=comment)
        p.review_count = count
        p.rating_avg = (total / count).quantize(Decimal("0.1"))
        p.save(update_fields=["review_count", "rating_avg"])
    return respond({"rating": float(p.rating_avg), "count": p.review_count}, 201)
