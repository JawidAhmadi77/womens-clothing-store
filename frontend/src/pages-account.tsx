import { useEffect, useMemo, useRef, useState, type Dispatch, type SetStateAction } from 'react';
import { motion, AnimatePresence, useReducedMotion } from 'framer-motion';
import type { Lang, Dict } from './i18n';
import { api, API_BASE, type Product, type ProductVariant, type Category, type Settings, type Me, type Order, type CustomOrder, type Review, type Discount, type GiftCard, type Stats, type Analytics, type Session, type ReturnRequest, type AuditEntry, type GenerationJob, type InventoryAlert, type Address, type Page, type AdminCustomer, type StockNotifyRow, type MediaRow } from './api';
type CartItem = { product: Product; size: string; qty: number };
import { userError, isNotFound } from './errors';
import { pname, cname, fmt, Icon, navigate, srcSet, productVariants, RetryNotice, type Ctx } from './components';
export function AuthForm({ t, onDone }: { t: Dict; onDone: () => void }) {
  const [challenge, setChallenge] = useState(''); const [otp, setOtp] = useState('');
  const [mode, setMode] = useState<'login' | 'register' | 'forgot'>('login'); const [u, setU] = useState(''); const [pw, setPw] = useState(''); const [em, setEm] = useState(''); const [err, setErr] = useState(''); const [msg, setMsg] = useState('');
  return <form className="form-card space-y-3" onSubmit={async e => {
    e.preventDefault(); setErr('');
    try { if (mode === 'forgot') { await api.resetRequest(em); setMsg(t.resetSent); return; }
      if (challenge) { const r = await api.login2fa(challenge, otp); localStorage.setItem('wc_token', r.access || ''); onDone(); return; }
      const r = mode === 'login' ? await api.login(u, pw) : await api.register(u, pw, em);
      if (r.requires_2fa && r.challenge) { setChallenge(r.challenge); return; }
      localStorage.setItem('wc_token', r.access || ''); onDone(); }
    catch (ex) { setErr(userError(ex, t)); }
  }}>
    {challenge ? <input required aria-label={t.enterCode} autoComplete="one-time-code" inputMode="numeric" placeholder={t.enterCode} value={otp} onChange={e => setOtp(e.target.value)} /> : <>
    {mode !== 'forgot' && <><label className="block"><span className="field-label">{t.username}</span>
      <input required aria-label={t.username} autoComplete="username" placeholder={t.username} value={u} onChange={e => setU(e.target.value)} /></label>
    <label className="block"><span className="field-label">{t.password}</span>
      <input required aria-label={t.password} autoComplete={mode === 'register' ? 'new-password' : 'current-password'} type="password" placeholder={t.password} value={pw} onChange={e => setPw(e.target.value)} /></label></>}
    {mode !== 'login' && <label className="block"><span className="field-label">{t.email}</span>
      <input required={mode === 'forgot'} aria-label={t.email} autoComplete="email" type="email" dir="ltr" placeholder={t.email} value={em} onChange={e => setEm(e.target.value)} /></label>}</>}
    {msg && <p className="text-sm" role="status">{msg}</p>}
    {err && <p className="text-[#8f0a3f] text-sm" role="alert">{err}</p>}
    <button className="btn-wine w-full py-3 font-bold">{challenge ? t.verifyCode : mode === 'login' ? t.login : mode === 'register' ? t.register : t.resetPassword}</button>
    <div className="flex justify-between text-sm"><button type="button" className="text-[#b30d4f] underline min-h-11 px-1" onClick={() => setMode(mode === 'login' ? 'register' : 'login')}>{mode === 'login' ? t.needAccount : t.haveAccount}</button>
    {mode === 'login' && <button type="button" className="text-[#b30d4f] underline min-h-11 px-1" onClick={() => setMode('forgot')}>{t.forgotPassword}</button>}</div>
  </form>;
}
export function Account({ t, lang }: Ctx) {
  const [me, setMe] = useState<Me | null>(null); const [tick, setTick] = useState(0);
  const [meFailed, setMeFailed] = useState('');
  useEffect(() => { if (localStorage.getItem('wc_token')) api.me()
    .then(m => { setMe(m); setMeFailed(''); })
    .catch(ex => { setMe(null); if (!isNotFound(ex) && (ex as { status?: number })?.status !== 401)
      setMeFailed(userError(ex, t)); }); }, [tick]);
  return <div className="max-w-xl mx-auto px-4 header-offset">
    <h1 className="font-display text-4xl sm:text-5xl">{t.account}</h1>
    {meFailed && <RetryNotice t={t} message={`${t.accountLoadFailed} ${meFailed}`}
      onRetry={() => setTick(x => x + 1)} className="mt-6" />}
    <div className="mt-6">{!me ? <AuthForm t={t} onDone={() => setTick(tick + 1)} /> : <div>
      <div className="form-card flex justify-between items-center">
        <span><b>{me.username}</b> <span className="text-xs text-[#5d5a52]">{t.role}: {me.role}</span>
        <span className="block text-sm text-[#b30d4f] font-semibold mt-1">{t.loyalty}: {fmt(me.loyalty_points || 0, lang)} {t.loyaltyPoints}</span></span>
        <button className="btn-ghost px-4 min-h-11 text-sm" onClick={async () => { await api.logout().catch(() => {}); localStorage.removeItem('wc_token'); setMe(null); }}>{t.logout}</button>
      </div>
      <SecurityPanel t={t} me={me} refresh={() => setTick(tick + 1)} />
      <PushPanel t={t} lang={lang} />
      <AddressBook t={t} me={me} refresh={() => setTick(tick + 1)} />
      <h2 className="font-display text-2xl mt-8">{t.myOrders}</h2>
      {me.orders?.length ? me.orders.map((o: Order) => <div key={o.id} className="panel-card p-4 mt-3 flex justify-between">
        <span><b>{o.code}</b> · {t[('st_' + o.status) as keyof Dict]}</span><b>{fmt(o.total_afn, lang)} {t.afn}</b></div>)
        : <p className="text-[#5d5a52] mt-2">{t.emptyBag}</p>}
    </div>}</div>
  </div>;
}

type DraftVariant = { color_en: string; color_fa: string; hex: string; card_url: string; worn_url: string; side_url: string; back_url: string; size_stock: Record<string, number> };
const blankVariant = (): DraftVariant => ({ color_en: '', color_fa: '', hex: '#b30d4f', card_url: '', worn_url: '', side_url: '', back_url: '', size_stock: {} });
const toDraftVariant = (v: ProductVariant): DraftVariant => ({ color_en: v.color_en || '', color_fa: v.color_fa || '',
  hex: v.hex || '#b30d4f', card_url: v.card_url || '', worn_url: v.worn_url || '', side_url: v.side_url || '',
  back_url: v.back_url || '', size_stock: { ...(v.size_stock || {}) } });
const ALL_SIZES = ['S', 'M', 'L', 'XL', 'Custom'];
/** Product editor (new + existing): sample toggle (default OFF for new),
 *  EN/FA description + fabric/care/fit, compare-at, sizes, sku and
 *  per-colour variant rows with card/worn/side/back photos + uploads.
 *  Publishing a real (non-sample, active) design requires name, price
 *  and both garment + worn photos. */
export function ProductEditor({ t, lang, cats, initial, onSaved, onCancel }: {
  t: Dict; lang: Lang; cats: Category[]; initial?: Product;
  onSaved: () => void; onCancel?: () => void }) {
  const [d, setD] = useState(() => ({
    slug: initial?.slug || '', category: initial?.category || cats[0]?.id || 1,
    name_en: initial?.name_en || '', name_fa: initial?.name_fa || '',
    desc_en: initial?.desc_en || '', desc_fa: initial?.desc_fa || '',
    sku: initial?.sku || '', price_afn: initial?.price_afn ?? 0,
    compare_at_afn: initial?.compare_at_afn ?? ('' as number | ''),
    stock: initial?.stock ?? 10, sizes: initial?.sizes?.length ? [...initial.sizes] : ['S', 'M', 'L', 'XL'],
    image_url: initial?.image_url || '', worn_image_url: initial?.worn_image_url || '',
    fabric_en: initial?.fabric_en || '', fabric_fa: initial?.fabric_fa || '',
    care_en: initial?.care_en || '', care_fa: initial?.care_fa || '',
    fit_en: initial?.fit_en || '', fit_fa: initial?.fit_fa || '',
    composition: initial?.composition || '',
    is_sample: initial ? !!initial.is_sample : false, // new designs are REAL by default
    featured: !!initial?.featured, active: initial ? initial.active !== false : true,
  }));
  const [variants, setVariants] = useState<DraftVariant[]>(() =>
    initial ? productVariants(initial).map(toDraftVariant) : []);
  const [err, setErr] = useState(''); const [busy, setBusy] = useState(false);
  const set = (k: string, v: unknown) => setD(prev => ({ ...prev, [k]: v }));
  const setVar = (i: number, patch: Partial<DraftVariant>) =>
    setVariants(vs => vs.map((v, j) => j === i ? { ...v, ...patch } : v));
  const upload = async (file: File | undefined, apply: (url: string) => void) => {
    if (!file) return; setErr('');
    const fd = new FormData(); fd.append('image', file);
    try { const r = await api.adminUpload(fd); apply(r.url); } catch (ex) { setErr(userError(ex, t)); }
  };
  const validate = (): string => {
    const vs = variants.filter(v => v.color_en.trim() || v.card_url || v.worn_url || v.side_url || v.back_url);
    if (vs.some(v => !v.color_en.trim() || (v.hex && !/^#[0-9a-fA-F]{6}$/.test(v.hex)))) return t.variantError;
    if (d.compare_at_afn !== '' && +d.compare_at_afn <= +d.price_afn) return t.compareAtError;
    if (d.active && !d.is_sample) { // publish gate for real designs
      const card = d.image_url || vs.find(v => v.card_url)?.card_url;
      const worn = d.worn_image_url || vs.find(v => v.worn_url)?.worn_url;
      if (!d.slug.trim() || !d.name_en.trim() || !d.name_fa.trim() || !(+d.price_afn > 0) || !card || !worn)
        return t.publishError;
    }
    if (!d.slug.trim() || !d.name_en.trim()) return t.publishError;
    return '';
  };
  const save = async (e: React.FormEvent) => {
    e.preventDefault();
    const problem = validate(); if (problem) { setErr(problem); return; }
    setBusy(true); setErr('');
    const vs = variants.filter(v => v.color_en.trim()).map(v => ({
      color_en: v.color_en.trim(), color_fa: v.color_fa.trim(), hex: v.hex,
      card_url: v.card_url, worn_url: v.worn_url, side_url: v.side_url, back_url: v.back_url,
      size_stock: Object.fromEntries(Object.entries(v.size_stock).filter(([, n]) => Number.isFinite(n))),
    }));
    const body = { ...d, price_afn: +d.price_afn, stock: +d.stock,
      compare_at_afn: d.compare_at_afn === '' ? null : +d.compare_at_afn,
      colors: vs.map(v => v.color_en), variants: vs,
      image_url: d.image_url || vs.find(v => v.card_url)?.card_url || '',
      worn_image_url: d.worn_image_url || vs.find(v => v.worn_url)?.worn_url || '' };
    try {
      if (initial) await api.adminPatchProduct(initial.id, body);
      else await api.adminCreateProduct(body);
      onSaved();
    } catch (ex) { setErr(userError(ex, t)); }
    setBusy(false);
  };
  const text = (k: string, label: string, opts: { dir?: string; area?: boolean; type?: string } = {}) => (
    <label key={k} className="text-sm">{label}
      {opts.area
        ? <textarea aria-label={label} dir={opts.dir} value={String((d as Record<string, unknown>)[k] ?? '')}
            onChange={e => set(k, e.target.value)} className="mt-1" />
        : <input aria-label={label} dir={opts.dir} type={opts.type || 'text'} min={opts.type === 'number' ? 0 : undefined}
            value={String((d as Record<string, unknown>)[k] ?? '')}
            onChange={e => set(k, opts.type === 'number' ? (e.target.value === '' ? '' : +e.target.value) : e.target.value)} className="mt-1" />}
    </label>);
  const uploadField = (label: string, url: string, apply: (u: string) => void) => (
    <label className="text-sm">{label}
      <input type="file" accept="image/jpeg,image/png,image/webp" aria-label={label} className="mt-1"
        onChange={e => upload(e.target.files?.[0], apply)} />
      {url && <img src={url} alt="" loading="lazy" className="w-14 aspect-[3/4] object-cover rounded-[2px] mt-2 border border-[#e3d9c8]" />}
    </label>);
  return <form noValidate className="form-card mt-4 space-y-4" onSubmit={save}>
    <h3 className="font-display text-xl">{initial ? `${t.edit}: ${pname(initial, lang)}` : t.addProduct}</h3>
    <div className="flex flex-wrap gap-5">
      <label className="text-sm font-semibold flex items-center gap-2 min-h-11">
        <input type="checkbox" className="!w-5 !h-5 accent-[#b30d4f]" checked={d.is_sample}
          onChange={e => set('is_sample', e.target.checked)} />{t.isSample}</label>
      <label className="text-sm flex items-center gap-2 min-h-11">
        <input type="checkbox" className="!w-5 !h-5 accent-[#b30d4f]" checked={d.active}
          onChange={e => set('active', e.target.checked)} />{t.active}</label>
      <label className="text-sm flex items-center gap-2 min-h-11">
        <input type="checkbox" className="!w-5 !h-5 accent-[#b30d4f]" checked={d.featured}
          onChange={e => set('featured', e.target.checked)} />{t.featured}</label>
    </div>
    <div className="grid sm:grid-cols-3 gap-3">
      {text('slug', 'Slug', { dir: 'ltr' })}
      {text('sku', t.sku, { dir: 'ltr' })}
      <label className="text-sm">{t.categorySlug}
        <select aria-label={t.categorySlug} value={d.category} onChange={e => set('category', +e.target.value)} className="mt-1">
          {cats.map(c => <option key={c.slug} value={c.id}>{cname(c, lang)}</option>)}</select></label>
      {text('name_en', `${t.name} (English)`)}
      {text('name_fa', `${t.name} (دری)`)}
      {text('price_afn', `${t.editPrice} (${t.afn})`, { type: 'number' })}
      {text('compare_at_afn', t.compareAt, { type: 'number' })}
      {text('stock', t.editStock, { type: 'number' })}
      {text('composition', t.composition)}
    </div>
    <div className="grid sm:grid-cols-2 gap-3">
      {text('desc_en', `${t.description} (English)`, { area: true })}
      {text('desc_fa', `${t.description} (دری)`, { area: true })}
      {text('fabric_en', `${t.fabric} (English)`)}
      {text('fabric_fa', `${t.fabric} (دری)`)}
      {text('care_en', `${t.care} (English)`)}
      {text('care_fa', `${t.care} (دری)`)}
      {text('fit_en', `${t.sizeFit} (English)`)}
      {text('fit_fa', `${t.sizeFit} (دری)`)}
    </div>
    <fieldset><legend className="text-sm font-semibold mb-1">{t.sizesLabel}</legend>
      <div className="flex gap-4 flex-wrap">{ALL_SIZES.map(sz =>
        <label key={sz} className="text-sm flex items-center gap-1.5 min-h-11">
          <input type="checkbox" className="!w-4 !h-4 accent-[#b30d4f]" checked={d.sizes.includes(sz)}
            onChange={e => set('sizes', e.target.checked ? [...d.sizes, sz] : d.sizes.filter(x => x !== sz))} />{sz}</label>)}
      </div></fieldset>
    <div className="grid sm:grid-cols-2 gap-3">
      {text('image_url', t.imageUrl, { dir: 'ltr' })}
      {text('worn_image_url', t.wornImageUrl, { dir: 'ltr' })}
      {uploadField(t.uploadCard, d.image_url, u => set('image_url', u))}
      {uploadField(t.uploadWorn, d.worn_image_url, u => set('worn_image_url', u))}
    </div>
    <fieldset className="border border-[#e3d9c8] rounded-[2px] p-4">
      <legend className="text-sm font-semibold px-2">{t.variants}</legend>
      {variants.map((v, i) => <div key={i} className="border-b border-[#f1eadf] py-4 space-y-3">
        <div className="grid sm:grid-cols-3 gap-3">
          <label className="text-sm">{t.colourEn}<input aria-label={t.colourEn} dir="ltr" value={v.color_en}
            onChange={e => setVar(i, { color_en: e.target.value })} className="mt-1" /></label>
          <label className="text-sm">{t.colourFa}<input aria-label={t.colourFa} value={v.color_fa}
            onChange={e => setVar(i, { color_fa: e.target.value })} className="mt-1" /></label>
          <label className="text-sm">{t.hexColour}
            <span className="flex gap-2 mt-1">
              <input type="color" aria-label={t.hexColour} value={/^#[0-9a-fA-F]{6}$/.test(v.hex) ? v.hex : '#b30d4f'}
                onChange={e => setVar(i, { hex: e.target.value })} className="!w-14 !p-1" />
              <input aria-label={t.hexColour} dir="ltr" value={v.hex}
                onChange={e => setVar(i, { hex: e.target.value })} className="min-w-0" />
            </span></label>
          {([['card_url', t.cardUrl], ['worn_url', t.wornUrl], ['side_url', t.sideUrl], ['back_url', t.backUrl]] as const).map(([k, l]) =>
            <label key={k} className="text-sm">{l}<input aria-label={l} dir="ltr" value={v[k]}
              onChange={e => setVar(i, { [k]: e.target.value })} className="mt-1" /></label>)}
          {uploadField(t.uploadCard, v.card_url, u => setVar(i, { card_url: u }))}
          {uploadField(t.uploadWorn, v.worn_url, u => setVar(i, { worn_url: u }))}
        </div>
        <div className="flex flex-wrap gap-3 items-end">
          <span className="text-sm font-semibold">{t.sizeStock}:</span>
          {['S', 'M', 'L', 'XL'].map(sz =>
            <label key={sz} className="text-xs">{sz}
              <input type="number" min="0" aria-label={`${t.sizeStock} ${sz}`} value={v.size_stock[sz] ?? ''}
                onChange={e => setVar(i, { size_stock: { ...v.size_stock, [sz]: e.target.value === '' ? 0 : +e.target.value } })}
                className="!w-20 !py-1.5 ms-1" /></label>)}
          <button type="button" className="text-[#9c2b5c] text-sm font-semibold min-h-11 px-2 ms-auto"
            onClick={() => setVariants(vs => vs.filter((_, j) => j !== i))}>{t.removeVariant}</button>
        </div>
      </div>)}
      <button type="button" className="btn-ghost px-5 py-2.5 text-sm font-semibold mt-3"
        onClick={() => setVariants(vs => [...vs, blankVariant()])}>+ {t.addVariant}</button>
    </fieldset>
    {err && <p className="text-[#8f0a3f] text-sm" role="alert">{err}</p>}
    <div className="flex gap-3 flex-wrap">
      <button disabled={busy} className="btn-wine px-7 py-3 font-semibold disabled:opacity-50">
        {busy ? t.loading : initial ? t.save : t.create}</button>
      {onCancel && <button type="button" className="btn-ghost px-7 py-3 font-semibold" onClick={onCancel}>{t.cancel}</button>}
    </div>
  </form>;
}


const AUTO_COLOURS: [string, string, string][] = [
  ['Burgundy','عنابی','#701627'],['Navy','سرمه‌ای','#22355e'],['Plum','بنفش','#571a44'],
  ['Charcoal','ذغالی','#3d3d3f'],['Blush','صورتی ملایم','#d193a8'],['Champagne','شامپاینی','#c3a87e'],
  ['Dusty Blue','آبی ملایم','#5d7a9e'],['Lilac','یاسی','#8f76b4'],['Ivory','عاجی','#efe3d0'],
  ['Black','سیاه','#1a171c'],['Dusty Rose','صورتی خاکی','#c0767f'],['Mustard','خردلی','#b57e1a']];
/** Owner-simple auto-pipeline: ONE photo + name/price -> card, model
 *  photo, 360 turn, colours and zoom built automatically. Status of
 *  every build is listed; publish is one tap when ready. */
export function AutoAddPanel({ t, lang, cats, onChanged }: { t: Dict; lang: Lang; cats: Category[]; onChanged: () => void }) {
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState('');
  const [nameEn, setNameEn] = useState(''); const [nameFa, setNameFa] = useState('');
  const [price, setPrice] = useState(''); const [stock, setStock] = useState('10');
  const [cat, setCat] = useState('');
  const [fabric, setFabric] = useState(''); const [modelHeight, setModelHeight] = useState(''); const [modelSize, setModelSize] = useState('M');
  const [original, setOriginal] = useState('Burgundy');
  const [more, setMore] = useState<string[]>(['Navy', 'Plum', 'Charcoal']);
  const [sizes, setSizes] = useState<string[]>(['S', 'M', 'L']);
  const [busy, setBusy] = useState(false); const [msg, setMsg] = useState(''); const [err, setErr] = useState('');
  const [jobs, setJobs] = useState<GenerationJob[]>([]);
  const [jobsFailed, setJobsFailed] = useState('');
  const loadJobs = () => { api.adminGenerationJobs()
    .then((r: { jobs: GenerationJob[] }) => { setJobs(r.jobs || []); setJobsFailed(''); })
    .catch(ex => setJobsFailed(userError(ex, t))); };
  useEffect(() => { loadJobs(); const iv = setInterval(loadJobs, 15000); return () => clearInterval(iv); }, []);
  const pick = (f: File | undefined) => { setFile(f || null); setPreview(f ? URL.createObjectURL(f) : ''); };
  const submit = async (e: React.FormEvent) => {
    e.preventDefault(); if (!file || busy) return;
    setBusy(true); setErr(''); setMsg('');
    try {
      const fd = new FormData();
      fd.append('image', file); fd.append('name_en', nameEn); fd.append('name_fa', nameFa || nameEn);
      fd.append('price_afn', price); fd.append('stock', stock);
      if (cat) fd.append('category', cat);
      fd.append('fabric_en', fabric); fd.append('fabric_fa', fabric);
      if (modelHeight) fd.append('model_height_cm', modelHeight);
      if (modelSize) fd.append('model_size', modelSize);
      fd.append('sizes', JSON.stringify(sizes));
      fd.append('colours', JSON.stringify([original, ...more.filter(c => c !== original)]));
      const r = await api.adminAutoProduct(fd) as { job: GenerationJob };
      setMsg(r.job.status === 'ready' ? t.autoReady : t.autoQueued);
      setFile(null); setPreview(''); setNameEn(''); setNameFa(''); setPrice('');
      loadJobs(); onChanged();
    } catch (ex) { setErr(userError(ex, t)); }
    setBusy(false);
  };
  const statusLabel = (s: string) => s === 'ready' ? t.autoStatusReady
    : s === 'processing' || s === 'queued' ? t.autoStatusProcessing
    : s === 'failed' ? t.autoStatusFailed : t.autoStatusAwaiting;
  return <section className="form-card !border-2 !border-[#b30d4f]/30 mt-8" data-auto-add>
    <h2 className="font-display text-2xl">{t.autoAdd}</h2>
    <p className="text-sm text-[#5d5a52] mt-1">{t.autoAddHint}</p>
    <form onSubmit={submit} className="grid sm:grid-cols-2 gap-4 mt-4">
      <label className="text-sm font-semibold">{t.autoPhoto}
        <input required type="file" accept="image/jpeg,image/png,image/webp" aria-label={t.autoPhoto}
          className="mt-2 w-full min-h-14" onChange={e => pick(e.target.files?.[0])} />
        {preview && <img src={preview} alt={t.autoPreview} className="mt-2 w-32 aspect-[3/4] object-cover rounded-[2px] border border-[#e3d9c8]" />}
      </label>
      <div className="space-y-3">
        <label className="text-sm block">{t.autoNameEn}<input required dir="ltr" aria-label={t.autoNameEn} value={nameEn} onChange={e => setNameEn(e.target.value)} className="mt-1" /></label>
        <label className="text-sm block">{t.autoNameFa}<input aria-label={t.autoNameFa} value={nameFa} onChange={e => setNameFa(e.target.value)} className="mt-1" /></label>
        <div className="grid grid-cols-2 gap-3">
          <label className="text-sm">{t.price} ({t.afn})<input required type="number" min="1" aria-label={t.price} value={price} onChange={e => setPrice(e.target.value)} className="mt-1" /></label>
          <label className="text-sm">{t.editStock}<input type="number" min="0" aria-label={t.editStock} value={stock} onChange={e => setStock(e.target.value)} className="mt-1" /></label>
        </div>
        <label className="text-sm block">{t.autoFabric}<input aria-label={t.autoFabric} value={fabric} onChange={e => setFabric(e.target.value)} className="mt-1" /></label>
        <div className="grid grid-cols-2 gap-3">
          <label className="text-sm">{t.autoModelHeight}<input type="number" min="0" aria-label={t.autoModelHeight} value={modelHeight} onChange={e => setModelHeight(e.target.value)} className="mt-1" /></label>
          <label className="text-sm">{t.autoModelSize}
            <select aria-label={t.autoModelSize} value={modelSize} onChange={e => setModelSize(e.target.value)} className="mt-1 w-full">
              {['S','M','L','XL'].map(s2 => <option key={s2} value={s2}>{s2}</option>)}
            </select></label>
        </div>
        {cats.length > 0 && <label className="text-sm block">{t.category}
          <select aria-label={t.category} value={cat} onChange={e => setCat(e.target.value)} className="mt-1 w-full">
            <option value="">{cname(cats[0], lang)}</option>
            {cats.map(c => <option key={c.id} value={c.id}>{cname(c, lang)}</option>)}
          </select></label>}
      </div>
      <div className="sm:col-span-2">
        <p className="text-sm font-semibold">{t.autoOriginalColour}</p>
        <div className="flex flex-wrap gap-2 mt-2" role="radiogroup" aria-label={t.autoOriginalColour}>
          {AUTO_COLOURS.map(([en, fa, hex]) => <button key={en} type="button" role="radio" aria-checked={original === en}
            onClick={() => setOriginal(en)} title={lang === 'fa' ? fa : en}
            className={'w-11 h-11 rounded-[2px] border-2 ' + (original === en ? 'border-[#b30d4f] ring-2 ring-[#b30d4f]/40' : 'border-[#e3d9c8]')}
            style={{ background: hex }}><span className="sr-only">{lang === 'fa' ? fa : en}</span></button>)}
        </div>
        <p className="text-sm font-semibold mt-4">{t.autoMoreColours}</p>
        <div className="flex flex-wrap gap-2 mt-2">
          {AUTO_COLOURS.filter(([en]) => en !== original).map(([en, fa, hex]) => {
            const on = more.includes(en);
            return <button key={en} type="button" aria-pressed={on} title={lang === 'fa' ? fa : en}
              onClick={() => setMore(on ? more.filter(c => c !== en) : [...more, en].slice(0, 5))}
              className={'w-11 h-11 rounded-[2px] border-2 ' + (on ? 'border-[#1c1917] ring-2 ring-[#1c1917]/30' : 'border-[#e3d9c8] opacity-50')}
              style={{ background: hex }}><span className="sr-only">{lang === 'fa' ? fa : en}</span></button>;
          })}
        </div>
        <div className="flex flex-wrap gap-2 mt-4" aria-label={t.size}>
          {ALL_SIZES.map(s => <button key={s} type="button" aria-pressed={sizes.includes(s)}
            onClick={() => setSizes(sizes.includes(s) ? sizes.filter(x => x !== s) : [...sizes, s])}
            className={'rounded-[2px] px-4 min-h-11 text-sm font-semibold border ' + (sizes.includes(s) ? 'bg-[#1c1917] text-white' : 'border-[#e3d9c8]')}>{s}</button>)}
        </div>
      </div>
      <div className="sm:col-span-2">
        <button disabled={busy || !file} className="btn-wine px-8 py-3.5 font-bold text-base disabled:opacity-40 w-full sm:w-auto">
          {busy ? t.autoBuilding : t.autoSubmit}</button>
        {msg && <p className="text-sm mt-2" role="status">{msg}</p>}
        {err && <p className="text-[#8f0a3f] text-sm mt-2" role="alert">{err}</p>}
      </div>
    </form>
    {jobsFailed && <RetryNotice t={t} message={jobsFailed} onRetry={loadJobs} className="mt-6" />}
    {jobs.length > 0 && <div className="mt-6">
      <h3 className="font-display text-lg font-bold">{t.autoJobs}</h3>
      <div className="space-y-2 mt-2">{jobs.map(j => <div key={j.id} data-job-status={j.status}
        className="border border-[#e3d9c8] rounded-[2px] p-3 flex flex-wrap items-center gap-3">
        <img src={j.worn_image_url || j.image_url} alt="" className="w-12 aspect-[3/4] object-cover rounded-[2px]" />
        <b className="flex-1 min-w-32">{lang === 'fa' ? j.name_fa : j.name_en}</b>
        <span className={'text-xs font-bold rounded-[2px] px-3 py-1.5 ' + (j.status === 'ready' ? 'bg-[#f6d7e4] text-[#8f0a3f]' : j.status === 'failed' ? 'bg-[#1c1917] text-[#f1eadf]' : 'bg-[#f1eadf] text-[#5d5a52]')}>
          {statusLabel(j.status)}</span>
        {j.status === 'ready' && !j.active && <button className="btn-wine px-5 min-h-11 text-sm font-bold"
          onClick={async () => { try { await api.adminPatchProduct(j.product_id, { active: true }); loadJobs(); onChanged(); } catch (ex) { setErr(userError(ex, t)); } }}>{t.autoPublish}</button>}
        {j.active && <span className="text-xs text-[#5d5a52]">{t.active} ✓</span>}
      </div>)}</div>
    </div>}
  </section>;
}

export function Admin(ctx: Ctx) {
  const { t, lang, setSettings } = ctx;
  const [me, setMe] = useState<Me | null>(null); const [tick, setTick] = useState(0);
  const [stats, setStats] = useState<Stats | null>(null); const [prods, setProds] = useState<Product[]>([]);
  const [orders, setOrders] = useState<Order[]>([]); const [customs, setCustoms] = useState<CustomOrder[]>([]);
  const [reviews, setReviews] = useState<Review[]>([]); const [setForm, setSetForm] = useState<Settings | null>(null); const [msg, setMsg] = useState('');
  const [discounts, setDiscounts] = useState<Discount[]>([]); const [analytics, setAnalytics] = useState<Analytics | null>(null); const [giftCards, setGiftCards] = useState<GiftCard[]>([]); const [ng, setNg] = useState({ code: '', amount_afn: 1000, active: true });
  const [returns, setReturns] = useState<ReturnRequest[]>([]); const [alerts, setAlerts] = useState<InventoryAlert[]>([]); const [audit, setAudit] = useState<AuditEntry[]>([]); const [abandoned, setAbandoned] = useState<{id:number;email:string;phone:string;total_afn:number;items:unknown[]}[]>([]); const [selected, setSelected] = useState<number[]>([]); const [bulkPct, setBulkPct] = useState(0);
  const [editing, setEditing] = useState<number | null>(null); const [editorKey, setEditorKey] = useState(0);
  const [nd, setNd] = useState({ code: '', percent: 10, max_uses: 0, active: true });
  const [loadFailed, setLoadFailed] = useState('');
  const [customers, setCustomers] = useState<AdminCustomer[]>([]); const [stockNotify, setStockNotify] = useState<StockNotifyRow[]>([]);
  const [subs, setSubs] = useState<{email:string;created_at:string}[]>([]); const [media, setMedia] = useState<MediaRow[]>([]);
  useEffect(() => { if (localStorage.getItem('wc_token')) api.me().then(setMe)
    .catch(ex => { setMe(null); if ((ex as { status?: number })?.status !== 401) setLoadFailed(userError(ex, t)); }); }, [tick]);
  const [totals, setTotals] = useState<Record<string, number>>({});
  const [pages, setPages] = useState<Record<string, number>>({});
  useEffect(() => {
    if (!me?.is_staff) return;
    // Paginated admin lists (50/page): first page only, "load more" appends.
    const fail = (ex: unknown) => setLoadFailed(userError(ex, t));
    const load = <T,>(key: string, fn: (page: number) => Promise<Page<T>>, set: Dispatch<SetStateAction<T[]>>) =>
      fn(1).then(pg => { set(pg.results); setTotals(x => ({ ...x, [key]: pg.count })); setPages(x => ({ ...x, [key]: 1 })); }).catch(fail);
    api.adminStats().then(setStats).catch(fail);
    load('prods', api.adminProducts, setProds); load('orders', api.adminOrders, setOrders);
    load('customs', api.adminCustom, setCustoms); load('reviews', api.adminReviews, setReviews);
    load('discounts', api.adminDiscounts, setDiscounts); load('giftCards', api.adminGiftCards, setGiftCards);
    load('returns', api.adminReturns, setReturns);
    api.adminSettings().then(setSetForm).catch(fail); api.adminAnalytics().then(setAnalytics).catch(fail);
    api.adminInventoryAlerts().then(setAlerts).catch(fail); api.adminAudit().then(setAudit).catch(fail); api.adminAbandoned().then(setAbandoned).catch(fail);
    api.adminStockNotify().then(setStockNotify).catch(fail);
    api.adminMedia().then(r => setMedia(r.results)).catch(fail);
    if (me.role === 'owner') {
      api.adminCustomers().then(r => setCustomers(r.results)).catch(fail);
      api.adminNewsletter().then(r => setSubs(r.subscribers)).catch(fail);
    }
  }, [me, tick]);
  const more = async <T,>(key: string, fn: (page: number) => Promise<Page<T>>, set: Dispatch<SetStateAction<T[]>>, cur: T[]) => {
    const n = (pages[key] || 1) + 1;
    const pg = await fn(n).catch(ex => { setLoadFailed(userError(ex, t)); return null; }); if (!pg) return;
    set([...cur, ...pg.results]); setPages(x => ({ ...x, [key]: n })); setTotals(x => ({ ...x, [key]: pg.count })); };
  const patch = (pr: Promise<unknown>) => { pr.then(() => { setMsg(t.saved); ctx.notify?.(t.saved); setTick(x => x + 1); })
    .catch(ex => { const m = userError(ex, t); setMsg(m); ctx.notify?.(m); }); };
  const loadMoreBtn = (key: string, shown: number, onClick: () => void) => (totals[key] || 0) > shown
    ? <button className="btn-ghost px-6 py-2.5 font-semibold mt-4" onClick={onClick}>{t.loadMore} ({shown}/{totals[key]})</button> : null;
  if (!me?.is_staff) return <div className="max-w-xl mx-auto px-4 header-offset"><h1 className="font-display text-4xl sm:text-5xl">{t.adminTitle}</h1>
    {loadFailed && <RetryNotice t={t} message={loadFailed} onRetry={() => { setLoadFailed(''); setTick(x => x + 1); }} className="mt-6" />}
    <div className="mt-6"><AuthForm t={t} onDone={() => setTick(tick + 1)} /></div></div>;
  return <div className="max-w-6xl mx-auto px-4 header-offset">
    <h1 className="font-display text-4xl sm:text-5xl">{t.adminTitle}</h1>
    {loadFailed && <RetryNotice t={t} message={`${loadFailed} ${t.showingSaved}`}
      onRetry={() => { setLoadFailed(''); setTick(x => x + 1); }} className="mt-6" />}
    {msg && <div role="status" aria-live="polite" className="fixed bottom-24 sm:bottom-6 left-1/2 -translate-x-1/2 z-[70] bg-[#1c1917] text-white px-5 py-2.5 rounded-[2px] shadow-xl whitespace-nowrap">{msg}</div>}
    {stats && <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-3 mt-6">
      {([[t.products, stats.products], [t.orders, stats.orders], [t.customOrders, stats.custom_orders], [t.pendingReviews, stats.pending_reviews], [t.revenue, fmt(stats.revenue_afn, lang) + ' ' + t.afn], [t.pipeline, fmt(stats.pipeline_afn || 0, lang) + ' ' + t.afn], [t.lowStock, stats.low_stock ?? 0]] as [string, string | number][]).map(([l, v]) =>
        <div key={l} className="panel-card p-4 text-center"><div className="font-display text-2xl text-[#b30d4f]">{v}</div><div className="text-xs text-[#5d5a52]">{l}</div></div>)}
    </div>}
    <AutoAddPanel t={t} lang={lang} cats={ctx.cats || []} onChanged={() => setTick(x => x + 1)} />
    <VisitorsPanel t={t} lang={lang} />
    {setForm && <section className="form-card mt-8">
      <h2 className="font-display text-2xl">{t.settings}</h2>
      <div className="grid sm:grid-cols-2 gap-3 mt-4">
        {[['business_name', t.businessName], ['facebook_url', 'Facebook URL'], ['telegram_url', 'Telegram URL'], ['whatsapp_number', 'WhatsApp'], ['delivery_fee_afn', t.delivery + ' (' + t.afn + ')'], ['usd_rate_afn', 'USD rate (AFN per $)'], ['eur_rate_afn', 'EUR rate (AFN per €)'], ['image_cdn_base', 'Image CDN base URL'], ['delivery_days_min', 'Delivery days min (0 = hide estimate)'], ['delivery_days_max', 'Delivery days max']].map(([k, l]) =>
          <label key={k} className="text-sm">{l}<input aria-label={l} dir="ltr" value={String((setForm as unknown as Record<string, unknown>)[k] ?? '')} onChange={e => setSetForm({ ...setForm, [k]: ['delivery_fee_afn','delivery_days_min','delivery_days_max','usd_rate_afn','eur_rate_afn'].includes(k) ? +e.target.value : e.target.value })} className="mt-1" /></label>)}
      </div>
      <div className="grid sm:grid-cols-2 gap-3 mt-4">
        <label className="text-sm flex items-center gap-2"><input type="checkbox" className="!w-5 !h-5 accent-[#b30d4f]" checked={!!setForm.bank_enabled} onChange={e => setSetForm({ ...setForm, bank_enabled: e.target.checked })} />{t.bankTransfer}</label>
        <label className="text-sm flex items-center gap-2"><input type="checkbox" className="!w-5 !h-5 accent-[#b30d4f]" checked={!!setForm.western_union_enabled} onChange={e => setSetForm({ ...setForm, western_union_enabled: e.target.checked })} />{t.westernUnion}</label>
        {[['payment_instructions_fa', t.paymentInstructions + ' (دری)'], ['payment_instructions_en', t.paymentInstructions + ' (English)']].map(([k, l]) =>
          <label key={k} className="text-sm">{l}<textarea aria-label={l} value={String((setForm as unknown as Record<string, unknown>)[k] ?? '')} onChange={e => setSetForm({ ...setForm, [k]: e.target.value })} className="mt-1" /></label>)}
      </div>
      <button className="btn-wine px-6 py-2.5 font-semibold mt-4" onClick={async () => { try { const s = await api.adminSaveSettings(setForm); setSettings?.(s); setMsg(t.saved); ctx.notify?.(t.saved); } catch (ex) { const m = userError(ex, t); setMsg(m); ctx.notify?.(m); } }}>{t.save}</button>
      {msg && <span className="ms-3 text-sm">{msg}</span>}
    </section>}
    <section className="mt-8"><h2 className="font-display text-2xl">{t.products}</h2>
      <div className="panel-card p-4 mt-4 flex flex-wrap gap-3 items-center">
        <b>{t.bulkEdit}</b>
        <label className="text-sm flex items-center gap-2"><input type="checkbox" className="!w-5 !h-5 accent-[#b30d4f]" checked={selected.length === prods.length && prods.length > 0} onChange={e => setSelected(e.target.checked ? prods.map(p => p.id) : [])} />{t.selectAll} ({selected.length})</label>
        <input aria-label={t.percent} type="number" value={bulkPct} onChange={e => setBulkPct(+e.target.value)} className="!w-24 !py-1.5" />
        <button disabled={!selected.length} className="btn-ghost px-4 py-2 text-sm font-semibold disabled:opacity-40" onClick={() => patch(api.adminBulkProducts({ ids: selected, price_percent: bulkPct }))}>{t.applyBulk} %</button>
        <button disabled={!selected.length} className="btn-ghost px-4 py-2 text-sm font-semibold disabled:opacity-40" onClick={() => patch(api.adminBulkProducts({ ids: selected, active: false }))}>{t.active} ✕</button>
        <label className="text-sm ms-auto">{t.importCsv}<input type="file" accept=".csv,text/csv" aria-label={t.importCsv} className="mt-1 !w-56" onChange={async e => { const f = e.target.files?.[0]; if (!f) return; const fd = new FormData(); fd.append('file', f); try { const r = await api.adminImportProducts(fd); setMsg(`${t.saved} +${r.created} ~${r.updated}`); setTick(tick + 1); } catch (ex) { setMsg(userError(ex, t)); } }} /></label>
      </div>
      <div className="space-y-2 mt-4">{prods.map(p => <div key={p.id} className="panel-card p-3 flex flex-wrap items-center gap-3">
        <input type="checkbox" aria-label={pname(p, lang)} className="!w-5 !h-5 accent-[#b30d4f]" checked={selected.includes(p.id)} onChange={e => setSelected(e.target.checked ? [...selected, p.id] : selected.filter(x => x !== p.id))} />
        <img src={p.image_url} srcSet={srcSet(p.image_url)} sizes="48px" alt="" loading="lazy" decoding="async" className="w-12 aspect-[3/4] object-cover rounded-[2px]" />
        <b className="flex-1 min-w-32">{pname(p, lang)}{p.is_sample ? ' · ' + t.sample : ''}</b>
        <label className="text-xs">{t.editPrice}<input aria-label={t.editPrice} type="number" defaultValue={p.price_afn} className="!w-28 !py-1 ms-1" onBlur={e => patch(api.adminPatchProduct(p.id, { price_afn: +e.target.value }))} /></label>
        <label className="text-xs">{t.editStock}<input aria-label={t.editStock} type="number" defaultValue={p.stock} className="!w-20 !py-1 ms-1" onBlur={e => patch(api.adminPatchProduct(p.id, { stock: +e.target.value }))} /></label>
        <label className="text-xs flex items-center gap-1.5 min-h-11"><input type="checkbox" className="!w-5 !h-5 accent-[#b30d4f]" defaultChecked={p.active !== false}
          onChange={e => { if (e.target.checked && !p.is_sample && !(p.price_afn > 0 && p.image_url && p.worn_image_url)) {
              e.target.checked = false; setMsg(t.publishError); ctx.notify?.(t.publishError); return; }
            patch(api.adminPatchProduct(p.id, { active: e.target.checked })); }} />{t.active}</label>
        <button className="btn-ghost px-4 min-h-11 text-sm font-semibold"
          onClick={() => setEditing(editing === p.id ? null : p.id)} aria-expanded={editing === p.id}>{t.edit}</button>
        <button className="text-[#9c2b5c] text-sm font-semibold min-h-11 px-2" onClick={() => { if (confirm(t.remove + '?')) api.adminDeleteProduct(p.id).then(() => setTick(tick + 1)).catch(ex => setMsg(userError(ex, t))); }}>{t.remove}</button>
        {editing === p.id && <div className="w-full"><ProductEditor t={t} lang={lang} cats={ctx.cats || []} initial={p}
          onCancel={() => setEditing(null)}
          onSaved={() => { setEditing(null); setMsg(t.saved); ctx.notify?.(t.saved); setTick(x => x + 1); }} /></div>}
      </div>)}
      {loadMoreBtn('prods', prods.length, () => more('prods', api.adminProducts, setProds, prods))}
<ProductEditor key={editorKey} t={t} lang={lang} cats={ctx.cats || []}
        onSaved={() => { setMsg(t.saved); ctx.notify?.(t.saved); setEditorKey(k => k + 1); setTick(x => x + 1); }} /></div>
    </section>
    <section className="mt-8"><h2 className="font-display text-2xl">{t.discounts}</h2>
      {discounts.map(d => <div key={d.id} className="panel-card p-3 mt-2 flex flex-wrap gap-3 items-center">
        <b dir="ltr">{d.code}</b><span>{d.percent}% · {d.used}{d.max_uses ? '/' + d.max_uses : ''}</span>
        <label className="text-xs flex items-center gap-1.5 ms-auto"><input type="checkbox" className="!w-5 !h-5 accent-[#b30d4f]" defaultChecked={d.active} onChange={e => patch(api.adminPatchDiscount(d.id, { active: e.target.checked }))} />{t.active}</label></div>)}
      {loadMoreBtn('discounts', discounts.length, () => more('discounts', api.adminDiscounts, setDiscounts, discounts))}
      <form className="form-card mt-3 grid sm:grid-cols-4 gap-3" onSubmit={async e => { e.preventDefault(); try { await api.adminCreateDiscount(nd); setTick(tick + 1); } catch (ex) { setMsg(userError(ex, t)); } }}>
        <label className="text-sm">{t.code}<input required dir="ltr" aria-label={t.code} value={nd.code} onChange={e => setNd({ ...nd, code: e.target.value.toUpperCase() })} className="mt-1" /></label>
        <label className="text-sm">{t.percent}<input required type="number" min="1" max="90" aria-label={t.percent} value={nd.percent} onChange={e => setNd({ ...nd, percent: +e.target.value })} className="mt-1" /></label>
        <label className="text-sm">{t.maxUses}<input type="number" min="0" aria-label={t.maxUses} value={nd.max_uses} onChange={e => setNd({ ...nd, max_uses: +e.target.value })} className="mt-1" /></label>
        <button className="btn-wine px-6 py-2.5 font-semibold self-end">{t.create}</button>
      </form>
    </section>
    {analytics && <section className="form-card mt-8">
      <div className="flex flex-wrap items-center gap-3"><h2 className="font-display text-2xl flex-1">{t.analytics}</h2>
      <button className="btn-ghost px-4 py-2 text-sm font-semibold" onClick={async () => { try { const r = await fetch(API_BASE+'/admin/orders.csv', { headers: { Authorization: 'Bearer ' + (localStorage.getItem('wc_token') || '') } }); if (!r.ok) throw new Error(); const b = await r.blob(); const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = 'orders.csv'; a.click(); } catch (ex) { const m = userError(ex, t); setMsg(m); ctx.notify?.(m); } }}>{t.exportCsv}</button>
      <button className="btn-ghost px-4 py-2 text-sm font-semibold" onClick={async () => { try { const d = await api.adminExport(); const b = new Blob([JSON.stringify(d, null, 2)], { type: 'application/json' }); const a = document.createElement('a'); a.href = URL.createObjectURL(b); a.download = 'store-backup.json'; a.click(); } catch (ex) { const m = userError(ex, t); setMsg(m); ctx.notify?.(m); } }}>{t.backupExport}</button></div>
      {analytics.funnel && <p className="text-sm text-[#5d5a52] mt-2">{t.funnel}: {Object.entries(analytics.funnel).map(([k, v]) => `${k} ${v}`).join(' · ')}</p>}
      <div className="grid sm:grid-cols-3 gap-5 mt-4 text-sm">
        <div><b>{t.byDay}</b>{analytics.by_day.length ? analytics.by_day.map(d => <div key={d.day} className="flex justify-between py-1"><span>{d.day}</span><span>{fmt(d.revenue_afn, lang)} {t.afn} · {d.orders}</span></div>) : <p className="text-[#5d5a52] py-1">—</p>}</div>
        <div><b>{t.byCategory}</b>{analytics.by_category.length ? analytics.by_category.map(c => <div key={c.category} className="flex justify-between py-1"><span>{c.category}</span><span>×{c.qty}</span></div>) : <p className="text-[#5d5a52] py-1">—</p>}</div>
        <div><b>{t.topProducts}</b>{analytics.top_products.length ? analytics.top_products.map(c => <div key={c.product_name} className="flex justify-between py-1"><span>{c.product_name}</span><span>×{c.qty}</span></div>) : <p className="text-[#5d5a52] py-1">—</p>}</div>
      </div></section>}
    <section className="mt-8"><h2 className="font-display text-2xl">{t.giftCards}</h2>
      {giftCards.map(g => <div key={g.id} className="panel-card p-3 mt-2 flex gap-3"><b dir="ltr">{g.code}</b><span>{t.amount}: {fmt(g.amount_afn, lang)} · {t.balance}: {fmt(g.balance_afn, lang)} {t.afn}</span></div>)}
      {loadMoreBtn('giftCards', giftCards.length, () => more('giftCards', api.adminGiftCards, setGiftCards, giftCards))}
      <form className="form-card mt-3 grid sm:grid-cols-3 gap-3" onSubmit={async e => { e.preventDefault(); try { await api.adminCreateGiftCard(ng); setTick(tick + 1); } catch (ex) { setMsg(userError(ex, t)); } }}>
        <label className="text-sm">{t.code}<input required dir="ltr" aria-label={t.code} value={ng.code} onChange={e => setNg({ ...ng, code: e.target.value.toUpperCase() })} className="mt-1" /></label>
        <label className="text-sm">{t.amount} ({t.afn})<input required type="number" min="1" aria-label={t.amount} value={ng.amount_afn} onChange={e => setNg({ ...ng, amount_afn: +e.target.value })} className="mt-1" /></label>
        <button className="btn-wine px-6 py-2.5 font-semibold self-end">{t.create}</button>
      </form></section>
    <section className="mt-8"><h2 className="font-display text-2xl">{t.orders}</h2>
      {orders.map(o => <div key={o.id} className="panel-card p-3 mt-2 flex flex-wrap gap-3 items-center">
        <b>{o.code}</b><span>{o.customer_name} · {o.phone}{o.city ? ' · ' + o.city : ''}</span><span className="text-sm text-[#5d5a52]">{(o.items || []).map(it => `${it.product_name} ${it.size}×${it.qty}`).join(', ')}</span><b>{fmt(o.total_afn, lang)} {t.afn}</b>
        <span className="text-xs text-[#5d5a52]">{o.payment_method} · {o.payment_status}</span>
        <select aria-label={t.paymentMethod} value={o.payment_status || 'unpaid'} className="!w-32 !py-1" onChange={e => patch(api.adminPatchOrder(o.id, { payment_status: e.target.value }))}>
          {['unpaid', 'paid', 'refunded'].map(x => <option key={x} value={x}>{x}</option>)}</select>
        <select aria-label={t.status} value={o.status} className="!w-40 !py-1 ms-auto" onChange={e => patch(api.adminPatchOrder(o.id, { status: e.target.value }))}>
          {['new', 'confirmed', 'sewing', 'ready', 'delivered', 'cancelled'].map(s => <option key={s} value={s}>{t[('st_' + s) as keyof Dict]}</option>)}
        </select></div>)}
      {loadMoreBtn('orders', orders.length, () => more('orders', api.adminOrders, setOrders, orders))}
    </section>
    <section className="mt-8"><h2 className="font-display text-2xl">{t.customOrders}</h2>
      {customs.map(c => <div key={c.id} className="panel-card p-3 mt-2">
        <div className="flex flex-wrap gap-3 items-center"><b>{c.code}</b><span>{c.customer_name} · {c.phone} · {c.category}</span>
        <select aria-label={t.status} value={c.status} className="!w-40 !py-1 ms-auto" onChange={e => patch(api.adminPatchCustom(c.id, { status: e.target.value }))}>
          {['new', 'confirmed', 'sewing', 'ready', 'delivered', 'cancelled'].map(s => <option key={s} value={s}>{t[('st_' + s) as keyof Dict]}</option>)}</select></div>
        <div className="text-sm text-[#5d5a52] mt-1">{c.description} {JSON.stringify(c.measurements)}</div>
        {c.reference_image && <a href={c.reference_image} target="_blank" rel="noreferrer" className="text-sm text-[#b30d4f] underline">{t.refPhoto}</a>}
        <div className="grid sm:grid-cols-2 gap-3 mt-3">
          <label className="text-sm">{t.quotedPrice}<input aria-label={t.quotedPrice} type="number" min="0" defaultValue={c.quoted_price_afn ?? ''} className="mt-1"
            onBlur={e => { const v = e.target.value === '' ? null : +e.target.value;
              if (v !== (c.quoted_price_afn ?? null)) patch(api.adminPatchCustom(c.id, { quoted_price_afn: v })); }} /></label>
          <label className="text-sm">{t.adminNoteLabel}<input aria-label={t.adminNoteLabel} defaultValue={c.admin_note || ''} className="mt-1"
            onBlur={e => { if (e.target.value !== (c.admin_note || '')) patch(api.adminPatchCustom(c.id, { admin_note: e.target.value })); }} /></label>
        </div></div>)}
      {loadMoreBtn('customs', customs.length, () => more('customs', api.adminCustom, setCustoms, customs))}
    </section>
    <section className="mt-8"><h2 className="font-display text-2xl">{t.returnRequests}</h2>
      {returns.map(r => <div key={r.id} className="panel-card p-3 mt-2 flex flex-wrap gap-3 items-center">
        <b>{r.code}</b><span>{r.order_code} · {r.kind}</span><span className="text-sm text-[#5d5a52] flex-1">{r.reason}</span>
        <select aria-label={t.status} value={r.status} className="!w-36 !py-1" onChange={e => patch(api.adminPatchReturn(r.id, { status: e.target.value }))}>
          {['new','approved','received','done','rejected'].map(x => <option key={x} value={x}>{x}</option>)}</select></div>)}
      {!returns.length && <p className="text-[#5d5a52] text-sm mt-2">—</p>}
      {loadMoreBtn('returns', returns.length, () => more('returns', api.adminReturns, setReturns, returns))}
    </section>
    <section className="mt-8 grid sm:grid-cols-2 gap-5">
      <div><h2 className="font-display text-2xl">{t.inventoryAlerts}</h2>
        {alerts.map(a => <div key={a.id} className="panel-card p-3 mt-2 flex gap-3 items-center">
          <span className="flex-1"><b>{a.name_en}</b> · {t.editStock}: {a.stock}</span>
          <button className="btn-ghost px-4 min-h-11 text-sm" onClick={() => patch(api.adminAckAlert(a.id))}>{t.acknowledge}</button></div>)}
        {!alerts.length && <p className="text-[#5d5a52] text-sm mt-2">—</p>}
        <h2 className="font-display text-2xl mt-8">{t.abandonedCarts}</h2>
        {abandoned.map(c => <div key={c.id} className="panel-card p-3 mt-2 text-sm">{c.email || c.phone || '—'} · {fmt(c.total_afn, lang)} {t.afn} · ×{c.items.length}</div>)}
        {!abandoned.length && <p className="text-[#5d5a52] text-sm mt-2">—</p>}
        {analytics && <><h2 className="font-display text-2xl mt-8">{t.zeroSearches}</h2>
        {analytics.zero_searches.map(z => <div key={z.query} className="panel-card p-3 mt-2 text-sm flex justify-between"><span>{z.query}</span><b>×{z.count}</b></div>)}
        {!analytics.zero_searches.length && <p className="text-[#5d5a52] text-sm mt-2">—</p>}</>}
      </div>
      <div><h2 className="font-display text-2xl">{t.auditLog}</h2>
        <div className="panel-card p-4 mt-2 space-y-2 text-sm max-h-96 overflow-y-auto">
          {audit.map(a => <div key={a.id} className="flex justify-between gap-3 border-b border-[#f1eadf] pb-2">
            <span><b>{a.action}</b> {a.target}<span className="block text-xs text-[#5d5a52]">{a.actor_name}</span></span>
            <span className="text-xs text-[#5d5a52] whitespace-nowrap">{new Date(a.created_at).toLocaleString()}</span></div>)}
          {!audit.length && <p className="text-[#5d5a52]">—</p>}
        </div>
      </div>
    </section>
    {me.role === 'owner' && <section className="mt-8"><h2 className="font-display text-2xl">{t.customers}</h2>
      {customers.map(c => <div key={c.id} className="panel-card p-3 mt-2 flex flex-wrap gap-3 items-center text-sm">
        <b>{c.username}</b>{c.email && <span dir="ltr" className="text-[#5d5a52]">{c.email}</span>}
        <span>{t.orders}: {fmt(c.orders, lang)} · {t.spentWord}: {fmt(c.spent_afn, lang)} {t.afn} · {t.loyalty}: {fmt(c.loyalty_points, lang)}</span>
        <span className="text-xs text-[#5d5a52] ms-auto">{t.joinedWord}: {new Date(c.date_joined).toLocaleDateString()}</span></div>)}
      {!customers.length && <p className="text-[#5d5a52] text-sm mt-2">—</p>}
    </section>}
    <section className="mt-8"><h2 className="font-display text-2xl">{t.stockNotifyList}</h2>
      {stockNotify.map(r => <div key={r.id} className="panel-card p-3 mt-2 flex flex-wrap gap-3 items-center text-sm">
        <b>{r.product_name}</b><span dir="ltr">{r.email || r.phone}</span>
        <span className="text-[#5d5a52]">{t.editStock}: {fmt(r.product_stock, lang)}</span>
        {r.notified ? <span className="text-xs font-bold text-[#8f0a3f] ms-auto">{t.notifiedWord} ✓</span>
          : <button className="btn-ghost px-4 min-h-11 text-sm ms-auto" onClick={() => patch(api.adminStockNotifyAck(r.id))}>{t.acknowledge}</button>}</div>)}
      {!stockNotify.length && <p className="text-[#5d5a52] text-sm mt-2">—</p>}
    </section>
    {me.role === 'owner' && <section className="mt-8"><h2 className="font-display text-2xl">{t.newsletterSubs} ({fmt(subs.length, lang)})</h2>
      <div className="panel-card p-4 mt-2 text-sm space-y-1.5 max-h-64 overflow-y-auto">
        {subs.map((s2, i) => <div key={i} className="flex justify-between gap-3"><span dir="ltr">{s2.email}</span>
          <span className="text-xs text-[#5d5a52]">{new Date(s2.created_at).toLocaleDateString()}</span></div>)}
        {!subs.length && <p className="text-[#5d5a52]">—</p>}
      </div>
    </section>}
    <section className="mt-8"><h2 className="font-display text-2xl">{t.mediaLibrary}</h2>
      <div className="grid grid-cols-3 sm:grid-cols-5 lg:grid-cols-8 gap-3 mt-3">
        {media.map(m => <div key={m.key} className="panel-card p-2 text-center">
          <img src={API_BASE.replace(/\/api\/v1$/, '') + m.url} alt="" loading="lazy" decoding="async" className="w-full aspect-[3/4] object-cover rounded-[2px]" />
          <div className="text-[11px] text-[#5d5a52] mt-1">{m.kind} · {Math.max(1, Math.round(m.size_bytes / 1024))} KB</div>
          <div className="text-[11px] font-bold">{m.referenced ? t.inUse : t.notInUse}</div>
          {me.role === 'owner' && !m.referenced && <button className="text-[#9c2b5c] text-xs font-semibold min-h-11 px-2"
            onClick={() => { if (confirm(t.remove + '?')) patch(api.adminDeleteMedia(m.key)); }}>{t.remove}</button>}
        </div>)}
      </div>
      {!media.length && <p className="text-[#5d5a52] text-sm mt-2">—</p>}
    </section>
    <section className="mt-8 mb-4"><h2 className="font-display text-2xl">{t.reviews}</h2>
      {reviews.map(r => <div key={r.id} className="panel-card p-3 mt-2 flex gap-3 items-center">
        <span className="flex-1"><b>{r.author_name}</b> {Array.from({length:r.rating}).map((_,i)=><Icon key={i} name="star" size={13} filled />)} — {r.text}
          {r.verified_purchase
            ? <span className="ms-2 inline-flex items-center gap-1 align-middle bg-[#f6d7e4] text-[#8f0a3f] rounded-[2px] px-2 py-0.5 text-[11px] font-bold"><Icon name="check" size={11} />{t.verifiedPurchase}{r.order_code ? ' · ' + r.order_code : ''}</span>
            : <span className="ms-2 text-[11px] font-bold text-[#5d5a52]">{t.pendingWord}</span>}</span>
        {!r.approved && r.verified_purchase && <button className="btn-wine px-4 min-h-11 text-sm" onClick={() => patch(api.adminPatchReview(r.id, { approved: true }))}>{t.approve}</button>}
        <button className="text-[#9c2b5c] text-sm font-semibold min-h-11 px-2" onClick={() => patch(api.adminDeleteReview(r.id))}>{t.remove}</button>
      </div>)}
      {loadMoreBtn('reviews', reviews.length, () => more('reviews', api.adminReviews, setReviews, reviews))}
    </section>
  </div>;
}
type VisitorEvent = { id: number; time: string; type: string; who: { name: string; email: string; anonymous: boolean }; visitor_id: string; city: string; country: string; device: string; browser: string; path: string; referrer: string; product: { slug: string; name_en: string; name_fa: string } | null };
type VisitorProduct = { slug: string; name_en: string; name_fa: string; image_url: string; likes: number; views: number };
type VisitorsData = { today: { visits: number; unique_visitors: number; likes: number; product_views: number; orders: number }; recent: VisitorEvent[]; recent_total: number; top_liked: VisitorProduct[]; top_viewed: VisitorProduct[]; likes_by_product: VisitorProduct[] };
export function VisitorsPanel({ t, lang }: { t: Dict; lang: Lang }) {
  const [data, setData] = useState<VisitorsData | null>(null); const [err, setErr] = useState(false);
  const load = async () => {
    try {
      const get = () => fetch(API_BASE + '/admin/visitors/?limit=50', { credentials: 'include', headers: { Authorization: 'Bearer ' + (localStorage.getItem('wc_token') || '') } });
      let r = await get();
      if (r.status === 401) { // access token expired: one cookie refresh, like api.ts
        const rr = await fetch(API_BASE + '/auth/refresh/', { method: 'POST', credentials: 'include', headers: { 'Content-Type': 'application/json' }, body: '{}' }).catch(() => null);
        if (rr?.ok) { const d = await rr.json().catch(() => ({})); if (d.access) { localStorage.setItem('wc_token', d.access); r = await get(); } }
      }
      if (!r.ok) throw new Error('visitors ' + r.status);
      setData(await r.json()); setErr(false);
    } catch { setErr(true); }
  };
  useEffect(() => { load(); const id = setInterval(load, 30000); return () => clearInterval(id); }, []);
  const pname2 = (p: { name_en: string; name_fa: string }) => lang === 'fa' ? (p.name_fa || p.name_en) : (p.name_en || p.name_fa);
  const cards: [string, number][] = data ? [[t.visitsToday, data.today.visits], [t.uniqueVisitors, data.today.unique_visitors], [t.likesToday, data.today.likes], [t.productViewsToday, data.today.product_views], [t.ordersToday, data.today.orders]] : [];
  return <section className="form-card mt-8" aria-label={t.visitorsLikes}>
    <div className="flex flex-wrap items-center gap-3">
      <h2 className="font-display text-2xl flex-1">{t.visitorsLikes}</h2>
      <span className="text-xs text-[#5d5a52]">{t.visitorsAuto}</span>
      <button className="btn-ghost px-4 py-2 text-sm font-semibold" onClick={load}>{t.refresh}</button>
    </div>
    <p className="text-sm text-[#5d5a52] mt-2">{t.anonymousNote}</p>
    {err && !data && <RetryNotice t={t} message={t.loadFailedHint} onRetry={() => void load()} className="mt-3" />}
    {!data && !err && <p className="text-sm text-[#5d5a52] mt-3">{t.loading}</p>}
    {data && <>
      <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 mt-4">
        {cards.map(([l, v]) => <div key={l} className="bg-[#faf6ee] border border-[#e3d9c8] rounded-[2px] p-4 text-center">
          <div className="font-display text-2xl text-[#b30d4f]">{fmt(v, lang)}</div><div className="text-xs text-[#5d5a52]">{l}</div></div>)}
      </div>
      <div className="grid lg:grid-cols-5 gap-5 mt-6">
        <div className="lg:col-span-3">
          <h3 className="font-display text-xl font-bold">{t.recentActivity}</h3>
          <div className="mt-2 space-y-2 max-h-[32rem] overflow-y-auto pe-1">
            {data.recent.map(e => <div key={e.id} className="border border-[#f1eadf] rounded-[2px] p-3 text-sm flex flex-wrap gap-x-3 gap-y-1 items-baseline">
              <b>{e.who.anonymous ? t.anonymousVisitor : e.who.name}</b>
              {!e.who.anonymous && e.who.email && <span className="text-xs text-[#5d5a52]" dir="ltr">{e.who.email}</span>}
              <span className="font-semibold text-[#b30d4f]">{t[('ev_' + e.type) as keyof Dict] || e.type}</span>
              {e.product && <span>{pname2(e.product) || e.product.slug}</span>}
              {!e.product && e.path && <span dir="ltr" className="text-[#5d5a52]">{e.path}</span>}
              <span className="text-xs text-[#5d5a52] ms-auto whitespace-nowrap">{new Date(e.time).toLocaleString()}</span>
              <span className="w-full text-xs text-[#5d5a52]">
                {[e.city, e.country].filter(Boolean).join(', ')}{e.device ? ' · ' + e.device : ''}{e.browser ? ' · ' + e.browser : ''}
                {e.referrer ? <> · <span dir="ltr">{e.referrer.replace(/^https?:\/\//, '').slice(0, 60)}</span></> : null}
              </span>
            </div>)}
            {!data.recent.length && <p className="text-[#5d5a52] text-sm">{t.noVisitorsYet}</p>}
          </div>
        </div>
        <div className="lg:col-span-2 space-y-6">
          <div>
            <h3 className="font-display text-xl font-bold">{t.topLiked}</h3>
            <div className="mt-2 space-y-2">
              {data.likes_by_product.map(p => <div key={p.slug} className="flex items-center gap-3 text-sm">
                <img src={p.image_url} alt="" loading="lazy" decoding="async" className="w-9 aspect-[3/4] object-cover rounded-[2px]" />
                <span className="flex-1">{pname2(p)}</span>
                <b className="text-[#b30d4f]">♥ {fmt(p.likes, lang)}</b>
                <span className="text-xs text-[#5d5a52]">{fmt(p.views, lang)} {t.viewsWord}</span>
              </div>)}
              {!data.likes_by_product.length && <p className="text-[#5d5a52] text-sm">—</p>}
            </div>
          </div>
          <div>
            <h3 className="font-display text-xl font-bold">{t.topViewed}</h3>
            <div className="mt-2 space-y-1.5 text-sm">
              {data.top_viewed.map(p => <div key={p.slug} className="flex justify-between gap-3">
                <span>{pname2(p)}</span><b>{fmt(p.views, lang)} {t.viewsWord}</b></div>)}
              {!data.top_viewed.length && <p className="text-[#5d5a52] text-sm">—</p>}
            </div>
          </div>
        </div>
      </div>
    </>}
  </section>;
}
export function ResetPassword({ t }: Ctx) {
  const params = new URLSearchParams(location.search);
  const [pw, setPw] = useState(''); const [msg, setMsg] = useState('');
  return <div className="max-w-xl mx-auto px-4 header-offset">
    <h1 className="font-display text-4xl sm:text-5xl">{t.resetPassword}</h1>
    <form className="form-card mt-6 space-y-3" onSubmit={async e => {
      e.preventDefault();
      try { await api.resetConfirm(params.get('uid') || '', params.get('token') || '', pw); setMsg(t.saved); setTimeout(() => navigate('/account'), 900); }
      catch (ex) { setMsg(userError(ex, t)); }
    }}>
      <input required type="password" aria-label={t.newPassword} autoComplete="new-password" placeholder={t.newPassword} value={pw} onChange={e => setPw(e.target.value)} />
      {msg && <p className="text-sm" role="status">{msg}</p>}
      <button className="btn-wine w-full py-3 font-bold">{t.resetPassword}</button>
    </form>
  </div>;
}
export function AddressBook({ t, me, refresh }: { t: Dict; me: Me; refresh: () => void }) {
  const [f, setF] = useState({ label: '', customer_name: '', phone: '', city: '', address: '', is_default: false });
  const [err, setErr] = useState('');
  return <section className="mt-8">
    <h2 className="font-display text-2xl">{t.addressBook}</h2>
    {(me.addresses || []).map((a: Address) => <div key={a.id} className="panel-card p-4 mt-3 flex gap-3 items-center">
      <span className="flex-1"><b>{a.label || a.customer_name}</b>{a.is_default ? ' · ' + t.defaultAddr : ''}<span className="block text-sm text-[#5d5a52]">{a.customer_name} · {a.phone} · {a.city} · {a.address}</span></span>
      <button aria-label={t.remove} className="text-[#9c2b5c] font-semibold text-sm min-h-11 px-2" onClick={() => api.deleteAddress(a.id).then(refresh).catch(ex => setErr(userError(ex, t)))}>{t.remove}</button>
    </div>)}
    <form className="form-card mt-4 grid sm:grid-cols-2 gap-3" onSubmit={async e => {
      e.preventDefault(); try { await api.addAddress(f); refresh(); } catch (ex) { setErr(userError(ex, t)); }
    }}>
      <h3 className="font-display text-xl sm:col-span-2">{t.addAddress}</h3>
      <input aria-label={t.label} placeholder={t.label} value={f.label} onChange={e => setF({ ...f, label: e.target.value })} />
      <input required aria-label={t.name} placeholder={t.name} value={f.customer_name} onChange={e => setF({ ...f, customer_name: e.target.value })} />
      <input required aria-label={t.phone} type="tel" placeholder={t.phone} value={f.phone} onChange={e => setF({ ...f, phone: e.target.value })} />
      <input aria-label={t.city} placeholder={t.city} value={f.city} onChange={e => setF({ ...f, city: e.target.value })} />
      <input required aria-label={t.address} placeholder={t.address} value={f.address} onChange={e => setF({ ...f, address: e.target.value })} className="sm:col-span-2" />
      <label className="flex items-center gap-2 text-sm"><input type="checkbox" className="!w-5 !h-5 accent-[#b30d4f]" checked={f.is_default} onChange={e => setF({ ...f, is_default: e.target.checked })} />{t.defaultAddr}</label>
      {err && <p className="text-[#8f0a3f] text-sm" role="alert">{err}</p>}
      <button className="btn-wine px-6 py-2.5 font-semibold">{t.addAddress}</button>
    </form>
  </section>;
}


export function SecurityPanel({ t, me, refresh }: { t: Dict; me: Me; refresh: () => void }) {
  const [secret, setSecret] = useState(''); const [uri, setUri] = useState(''); const [code, setCode] = useState(''); const [pw, setPw] = useState('');
  const [recovery, setRecovery] = useState<string[]>([]); const [msg, setMsg] = useState('');
  const [sessions, setSessions] = useState<Session[]>([]);
  const load = () => api.sessions().then(setSessions)
    .catch(ex => setMsg(userError(ex, t)));
  useEffect(() => { load(); }, []);
  return <section className="mt-8 form-card">
    <h2 className="font-display text-2xl">{t.twoFactor}</h2>
    {me.two_factor
      ? <div className="mt-3 flex flex-wrap gap-2 items-center">
          <span className="text-sm font-semibold text-[#b30d4f]">2FA</span>
          <input aria-label={t.currentPassword} autoComplete="current-password" type="password" placeholder={t.currentPassword} value={pw} onChange={e => setPw(e.target.value)} className="!w-52" />
          <input aria-label={t.enterCode} autoComplete="one-time-code" inputMode="numeric" placeholder={t.enterCode} value={code} onChange={e => setCode(e.target.value)} className="!w-44" />
          <button className="btn-ghost px-4 py-2 text-sm font-semibold" onClick={async () => { try { await api.twoFactorDisable(code, pw); setPw(''); setCode(''); refresh(); } catch (ex) { setMsg(userError(ex, t)); } }}>{t.disable2fa}</button>
        </div>
      : !secret
        ? <button className="btn-wine px-5 py-2.5 font-semibold mt-3" onClick={async () => { try { const r = await api.twoFactorSetup(); setSecret(r.secret); setUri(r.otpauth_uri); } catch (ex) { setMsg(userError(ex, t)); } }}>{t.setup2fa}</button>
        : <div className="mt-3 space-y-3">
            <p className="text-sm break-all" dir="ltr"><b>{secret}</b></p>
            <p className="text-xs text-[#5d5a52] break-all" dir="ltr">{uri}</p>
            <div className="flex gap-2 flex-wrap">
              <input aria-label={t.enterCode} autoComplete="one-time-code" inputMode="numeric" placeholder={t.enterCode} value={code} onChange={e => setCode(e.target.value)} className="!w-44" />
              <button className="btn-wine px-5 py-2.5 font-semibold" onClick={async () => { try { const r = await api.twoFactorConfirm(code); setRecovery(r.recovery_codes || []); setSecret(''); refresh(); } catch (ex) { setMsg(userError(ex, t)); } }}>{t.verifyCode}</button>
            </div>
          </div>}
    {recovery.length > 0 && <div className="mt-4 bg-[#f1eadf] rounded-[2px] p-4">
      <b className="text-sm">{t.recoveryCodes}</b>
      <div className="grid grid-cols-2 gap-1 mt-2 font-mono text-sm" dir="ltr">{recovery.map(c => <span key={c}>{c}</span>)}</div></div>}
    {msg && <p className="text-sm mt-2" role="status">{msg}</p>}
    <h3 className="font-display text-xl font-bold mt-7">{t.sessions}</h3>
    {sessions.map(sn => <div key={sn.id} className="flex gap-3 items-center border-t border-[#f1eadf] py-2.5 text-sm">
      <span className="flex-1"><b>{sn.device || 'Browser'}</b><span className="block text-xs text-[#5d5a52]">{new Date(sn.created_at).toLocaleString()}{sn.revoked_at ? ' · ✕' : ''}</span></span>
      {!sn.revoked_at && <button className="text-[#9c2b5c] font-semibold min-h-11 px-2" onClick={() => api.revokeSession(sn.id).then(load).catch(ex => setMsg(userError(ex, t)))}>{t.revoke}</button>}
    </div>)}
  </section>;
}

export function PushPanel({ t, lang }: { t: Dict; lang: Lang }) {
  const [msg, setMsg] = useState('');
  const enable = async () => {
    try {
      const cfg = await api.pushConfig();
      if (!cfg.configured) { setMsg(t.notifNotConfigured); return; }
      if (!('serviceWorker' in navigator) || !('PushManager' in window)) { setMsg(t.notifDenied); return; }
      const perm = await Notification.requestPermission();
      if (perm !== 'granted') { setMsg(t.notifDenied); return; }
      const reg = await navigator.serviceWorker.ready;
      const key = Uint8Array.from(atob(cfg.vapid_public_key.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0));
      const sub = await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: key });
      await api.pushSubscribe({ endpoint: sub.endpoint, keys: sub.toJSON().keys, lang });
      setMsg(t.notifOn);
    } catch (ex) { setMsg(userError(ex, t)); }
  };
  return <section className="form-card mt-5">
    <h2 className="font-display text-2xl">{t.notifications}</h2>
    <button className="btn-ghost px-5 py-2 font-semibold text-sm mt-3" onClick={enable}>{t.enableNotifications}</button>
    {msg && <p className="text-sm mt-2" role="status">{msg}</p>}
  </section>;
}
