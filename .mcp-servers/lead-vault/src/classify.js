/**
 * Vertical taxonomy + geo parsing.
 *
 * Two independent signals feed the same taxonomy:
 *   - campaign name tail   ("Charlie's Cleaning Company - RE/PM"  -> re_pm)
 *   - per-lead industry    (custom_fields.informalIndustry: "hvac contractor" -> hvac)
 * The lead-level signal wins when it resolves, because a catch-all "Commercial"
 * campaign holds leads from a dozen real industries.
 */

// Order matters: first match wins, so put the specific ahead of the generic.
export const VERTICALS = [
  { slug: 're_pm', label: 'Real Estate / Property Management', patterns: [
    /\bre\s*\/\s*pm\b/, /\bpm\s*\/\s*re\b/, /\bre\/pm\/hoa\b/, /\bhoa\b/,
    /property manage/, /property manager/, /\bapartment/, /\bmulti[- ]?family\b/,
    /real estate/, /\brealtor/, /\brealty\b/, /brokerage/, /\blandlord/, /\bleasing\b/,
    /condo|condominium/, /\bproperty\b/,
  ] },
  { slug: 'senior_living', label: 'Senior Living / Assisted Living / Hospice', patterns: [
    /senior living/, /assisted living/, /\bhospice\b/, /nursing home/, /retirement (home|community)/,
    /memory care/, /\bsenior care\b/, /long[- ]term care/, /senior citizen/, /\belder(ly)? care\b/,
    /\baged care\b/, /care home\b/, /adult day care/, /\bgroup home\b/,
  ] },
  { slug: 'medical_dental', label: 'Medical / Dental / Healthcare', patterns: [
    /\bmedical\b/, /\bdental\b/, /\bdentist/, /\bclinic\b/, /\bhospital\b/, /health ?care/,
    /\bphysician/, /\bdoctor/, /\bortho(dontic|pedic)/, /\bpediatric/, /diagnostic/,
    /\bveterinar/, /\bvet clinic\b/, /\bchiropract/, /\bdermatolog/, /\boptometr/, /urgent care/,
    /\bpharmac/, /\bsurgery\b/, /\bsurgical\b/, /\bmed spa\b/, /physical therapy/,
  ] },
  { slug: 'hvac', label: 'HVAC', patterns: [
    /\bhvac\b/, /heating (and|&|\/) (air|cooling)/, /\bair conditioning/, /\bfurnace\b/,
    /heating contractor/, /cooling contractor/, /\brefrigeration\b/, /\bmechanical contractor/,
  ] },
  { slug: 'plumbing', label: 'Plumbing', patterns: [/\bplumb(er|ing)/, /\bdrain (cleaning|service)/, /\bseptic\b/] },
  { slug: 'electrical', label: 'Electrical', patterns: [/\belectrician/, /\belectrical contractor/, /\belectrical\b/] },
  { slug: 'roofing', label: 'Roofing', patterns: [/\broof(er|ing)\b/, /\broofs\b/] },
  { slug: 'gutters', label: 'Gutters', patterns: [/\bgutter/, /\bdownspout/, /\bsoffit|fascia\b/] },
  { slug: 'painting', label: 'Painting', patterns: [/\bpaint(er|ing|ers)\b/, /\bdrywall\b/] },
  { slug: 'landscaping', label: 'Landscaping / Lawn / Snow', patterns: [
    /\blandscap/, /\blawn (care|service|maintenance)/, /\btree (service|care|removal)/,
    /\bsnow (removal|plow)/, /\birrigation\b/, /\bhardscape/, /\bnursery\b/, /\bgarden center/,
  ] },
  { slug: 'construction', label: 'Construction / General Contractors', patterns: [
    /general contractor/, /\bconstruction\b/, /\bbuilder/, /\bremodel/, /\brenovation/,
    /\bcontractor\b/, /\bconcrete\b/, /\bmasonry\b/, /\bframing\b/, /\bexcavat/, /\bdemolition\b/,
    /\bhome improvement/, /\bcarpent/, /\bflooring\b/, /\bwindow (and|&) door/,
  ] },
  { slug: 'cleaning', label: 'Cleaning / Janitorial', patterns: [
    /\bjanitorial\b/, /\bcleaning\b/, /\bcleaners?\b/, /\bmaid\b/, /\bhousekeeping\b/,
    /\bcarpet clean/, /\bpressure wash/, /\bpower wash/, /\bwindow clean/, /\bhood clean/,
    /\bduct clean/, /\brestoration\b/, /\bdisaster recovery\b/,
  ] },
  { slug: 'restaurant_food', label: 'Restaurants / Food Service', patterns: [
    /\brestaurant/, /\bcafe\b|\bcafé\b/, /\bcoffee shop/, /\bdiner\b/, /\bbakery\b/,
    /\bbar\b|\bpub\b|\btavern\b/, /\bbrewery\b/, /\bcatering\b/, /food service/, /\bfood truck/,
    /\bpizzeria\b/, /\bdeli\b/, /\bfast food\b/, /\btakeout\b/, /\bgrill\b/, /\bwinery\b/,
  ] },
  { slug: 'hospitality', label: 'Hotels / Hospitality', patterns: [
    /\bhotel/, /\bmotel/, /\bresort\b/, /\binn\b/, /\bhospitality\b/, /bed (and|&) breakfast/,
    /\bevent venue/, /banquet hall/,
  ] },
  { slug: 'education', label: 'Schools / Education / Childcare', patterns: [
    /\bschool\b/, /\buniversity\b/, /\bcollege\b/, /\bacademy\b/, /\bdaycare\b|\bday care\b/,
    /\bchildcare\b|\bchild care\b/, /\bpreschool\b/, /\btutor/, /kids camp/, /summer camp/,
    /\bmontessori\b/, /education/,
  ] },
  { slug: 'religious', label: 'Churches / Religious', patterns: [/\bchurch\b/, /\bsynagogue\b/, /\bmosque\b/, /\bparish\b/, /\bministr/, /\btemple\b/] },
  { slug: 'fitness', label: 'Gyms / Fitness / Recreation', patterns: [
    /\bgym\b/, /\bfitness\b/, /\byoga\b/, /\bpilates\b/, /crossfit/, /\bathletic club/,
    /\brecreation\b/, /\bsports complex/, /\bdance studio/, /\bgolf (course|club)\b/,
    /\bcountry club\b/, /\bbowling\b/, /\bswim(ming)? (club|school)\b/,
  ] },
  { slug: 'salon_spa', label: 'Salons / Spas / Personal Care', patterns: [
    /\bsalon\b/, /\bspa\b/, /\bbarber/, /\bnail\b/, /\bmassage\b/, /\btanning\b/, /\bbeauty\b/,
  ] },
  { slug: 'automotive', label: 'Automotive', patterns: [
    /\bauto (repair|body|shop|dealer)/, /\bautomotive\b/, /\bcar (wash|dealer)/, /\bdealership\b/,
    /\bmechanic\b/, /\btire\b/, /\bcollision\b/, /\bbody shop/,
  ] },
  { slug: 'trucking_logistics', label: 'Trucking / Logistics / Warehouse', patterns: [
    /\btrucking\b/, /\bfreight\b/, /\blogistics\b/, /\bcourier\b/, /\bdistribution\b/,
    /\bwarehouse\b/, /\bfleet\b/, /\bmoving compan/, /\bshipping\b/, /\bthird[- ]party logistics|3pl\b/,
  ] },
  { slug: 'industrial', label: 'Industrial / Manufacturing', patterns: [
    /\bmanufactur/, /\bindustrial\b/, /\bfactory\b/, /\bfabricat/, /\bmachine shop/,
    /\bplant\b/, /\bmill\b/, /\bfoundry\b/, /\bprocessing plant/,
  ] },
  { slug: 'insurance', label: 'Insurance', patterns: [/\binsurance\b/, /\binsurance agenc/, /\bunderwrit/, /\bbroker(age)? insurance\b/] },
  { slug: 'finance_accounting', label: 'Finance / Accounting', patterns: [
    /\baccount(ing|ant)/, /\bcpa\b/, /\bbookkeep/, /\btax (prep|service)/, /\bfinancial (advis|planning|service)/,
    /\bbank\b/, /\bcredit union/, /\bmortgage\b/, /\bwealth manage/, /\binvestment\b/,
  ] },
  { slug: 'legal', label: 'Legal', patterns: [/\blaw (firm|office)/, /\battorney/, /\blawyer/, /\blegal service/, /\bparalegal\b/] },
  { slug: 'it_services', label: 'IT Services / MSP / Tech', patterns: [
    /\bit (service|support|company|consult|provider)/, /\bmsp\b/, /managed service/,
    /\bcyber ?security\b/, /\bsoftware\b/, /\btechnology (service|solution|compan)/, /\bnetwork (service|support)/,
    /\bcomputer (repair|service)/, /\bsaas\b/,
  ] },
  { slug: 'retail', label: 'Retail', patterns: [
    /\bretail\b/, /\bstore\b/, /\bshop\b/, /\bboutique\b/, /\bgrocery\b/, /\bsupermarket\b/,
    /\bconvenience store/, /\bfurniture\b/, /\bpharmacy\b/,
  ] },
  { slug: 'nonprofit', label: 'Nonprofit / Association', patterns: [/\bnon[- ]?profit\b/, /\bcharity\b/, /\bfoundation\b/, /\bassociation\b/, /\bchamber of commerce/] },
  { slug: 'government', label: 'Government / Municipal', patterns: [
    /\bgovernment\b/, /\bmunicipal/, /\bcity of\b/, /\bcounty of\b/, /\bpublic works\b/,
    /\bfire (department|district)/, /\bpolice department/, /\bschool district/,
  ] },
  { slug: 'security_services', label: 'Security Services', patterns: [/\bsecurity (service|company|guard|system)/, /\balarm\b/, /\bsurveillance\b/, /\blocksmith\b/] },
  { slug: 'pest_control', label: 'Pest Control', patterns: [/\bpest control/, /\bexterminat/, /\bwildlife removal/, /\btermite\b/] },
  { slug: 'commercial_general', label: 'Commercial (catch-all)', patterns: [
    /\bdirect commercial\b/, /\bcommercial businesses?\b/, /\bcommercial\b/, /\bgeneral business/,
    /\bb2b\b/, /\bbusinesses?\b/, /\bgeneral\b/, /\ball verticals?\b/, /\bmixed\b/,
  ] },
];

const VERTICAL_BY_SLUG = new Map(VERTICALS.map((v) => [v.slug, v]));
export const UNKNOWN = { slug: 'unclassified', label: 'Unclassified' };

export function verticalLabel(slug) {
  return VERTICAL_BY_SLUG.get(slug)?.label ?? (slug === UNKNOWN.slug ? UNKNOWN.label : slug);
}

export function isKnownVertical(slug) {
  return VERTICAL_BY_SLUG.has(slug) || slug === UNKNOWN.slug;
}

function normalize(text) {
  return String(text || '')
    .toLowerCase()
    .replace(/[‘’“”]/g, "'")
    .replace(/\s+/g, ' ')
    .trim();
}

/** Classify free text into a taxonomy slug. Returns null when nothing matches. */
export function classifyText(text) {
  const s = normalize(text);
  if (!s) return null;
  for (const v of VERTICALS) {
    for (const p of v.patterns) {
      if (p.test(s)) return v.slug;
    }
  }
  return null;
}

/**
 * "Rolling Suds of San Diego - La Jolla (Jane Tann) - RE/PM/HOA"
 *   client        = "Rolling Suds of San Diego - La Jolla (Jane Tann)"
 *   client_base   = "Rolling Suds of San Diego - La Jolla"   (contact paren stripped)
 *   vertical_raw  = "RE/PM/HOA"
 */
export function parseCampaignName(name) {
  const clean = String(name || '').replace(/\s+/g, ' ').trim();
  // Operators are inconsistent about spacing: " - ", " -", "- ". Require whitespace
  // on at least one side so hyphenated words ("Mid-Atlantic") never split.
  const parts = clean.split(/(?:\s+-\s*|\s*-\s+)/);
  let client = clean;
  let verticalRaw = null;
  if (parts.length >= 2) {
    verticalRaw = parts[parts.length - 1].trim();
    client = parts.slice(0, -1).join(' - ').trim();
  }
  const clientBase = client.replace(/\s*\([^)]*\)\s*/g, ' ').replace(/\s+/g, ' ').trim() || client;
  return { client, clientBase, verticalRaw };
}

const STATES = {
  alabama: 'AL', alaska: 'AK', arizona: 'AZ', arkansas: 'AR', california: 'CA', colorado: 'CO',
  connecticut: 'CT', delaware: 'DE', florida: 'FL', georgia: 'GA', hawaii: 'HI', idaho: 'ID',
  illinois: 'IL', indiana: 'IN', iowa: 'IA', kansas: 'KS', kentucky: 'KY', louisiana: 'LA',
  maine: 'ME', maryland: 'MD', massachusetts: 'MA', michigan: 'MI', minnesota: 'MN',
  mississippi: 'MS', missouri: 'MO', montana: 'MT', nebraska: 'NE', nevada: 'NV',
  'new hampshire': 'NH', 'new jersey': 'NJ', 'new mexico': 'NM', 'new york': 'NY',
  'north carolina': 'NC', 'north dakota': 'ND', ohio: 'OH', oklahoma: 'OK', oregon: 'OR',
  pennsylvania: 'PA', 'rhode island': 'RI', 'south carolina': 'SC', 'south dakota': 'SD',
  tennessee: 'TN', texas: 'TX', utah: 'UT', vermont: 'VT', virginia: 'VA', washington: 'WA',
  'west virginia': 'WV', wisconsin: 'WI', wyoming: 'WY', 'district of columbia': 'DC',
  'puerto rico': 'PR',
};
const VALID_ABBR = new Set(Object.values(STATES));

function toStateAbbr(raw) {
  if (!raw) return null;
  const s = String(raw).trim().replace(/\.$/, '');
  if (s.length === 2 && VALID_ABBR.has(s.toUpperCase())) return s.toUpperCase();
  return STATES[s.toLowerCase()] ?? null;
}

const TRAILING_COUNTRY = /,\s*(united states(\s+of\s+america)?|usa|u\.s\.a?\.?|us)\s*$/i;

/** Scraped rows use these as "no address" placeholders rather than an empty string. */
const PLACEHOLDER = /^(-+|n\/?a|none|null|unknown|not (available|provided)|\.|,)$/i;

export function isPlaceholder(v) {
  const s = String(v ?? '').trim();
  return s === '' || PLACEHOLDER.test(s);
}

/**
 * custom_fields city values are free text and sometimes carry prose
 * ("Corporate Offices in Helena"). Keep the part that looks like a place name.
 */
export function cleanCityGuess(raw) {
  if (isPlaceholder(raw)) return null;
  let s = String(raw).replace(/\s+/g, ' ').trim();
  s = s.replace(/^.*\b(?:in|near|serving|based in|located in)\s+/i, '');
  // Trailing qualifiers can stack ("Denver Metro Area") — strip until stable.
  let prev;
  do {
    prev = s;
    s = s.replace(/\s*\b(area|metro|region|county|and surrounding.*)$/i, '').trim();
  } while (s !== prev);
  s = s.replace(/[.,;]+$/, '').trim();
  if (!s || s.length > 40 || /\d/.test(s)) return null;
  return s;
}

/**
 * Parse a Smartlead `location` string into street/city/state/zip.
 * Real-world shapes seen on the account:
 *   "6302 Texaco Dr, Eau Claire, WI 54703"
 *   "1604 E Broad St, Richmond, VA 23219, United States"
 *   "Denver, CO"
 *   "CO 80219"
 */
export function parseLocation(raw) {
  const out = { street: null, city: null, state: null, zip: null };
  if (isPlaceholder(raw)) return out;
  let s = String(raw).replace(/\s+/g, ' ').trim();
  s = s.replace(TRAILING_COUNTRY, '').trim().replace(/,+$/, '').trim();
  if (!s) return out;

  // street..., City, ST 12345
  let m = s.match(/^(.*),\s*([^,]+),\s*([A-Za-z]{2}|[A-Za-z ]{4,20})\.?\s+(\d{5})(?:-\d{4})?$/);
  if (m && toStateAbbr(m[3])) {
    out.street = m[1].trim() || null;
    out.city = m[2].trim() || null;
    out.state = toStateAbbr(m[3]);
    out.zip = m[4];
    return out;
  }
  // City, ST 12345
  m = s.match(/^([^,]+),\s*([A-Za-z]{2}|[A-Za-z ]{4,20})\.?\s+(\d{5})(?:-\d{4})?$/);
  if (m && toStateAbbr(m[2])) {
    out.city = m[1].trim() || null;
    out.state = toStateAbbr(m[2]);
    out.zip = m[3];
    return out;
  }
  // street..., City, ST      (no zip)
  m = s.match(/^(.*),\s*([^,]+),\s*([A-Za-z]{2})\.?$/);
  if (m && toStateAbbr(m[3])) {
    out.street = m[1].trim() || null;
    out.city = m[2].trim() || null;
    out.state = toStateAbbr(m[3]);
    return out;
  }
  // City, ST
  m = s.match(/^([^,]+),\s*([A-Za-z]{2}|[A-Za-z ]{4,20})\.?$/);
  if (m && toStateAbbr(m[2])) {
    out.city = m[1].trim() || null;
    out.state = toStateAbbr(m[2]);
    return out;
  }
  // last-resort scavenge: any "ST 12345" or bare 5-digit zip
  m = s.match(/\b([A-Z]{2})\s+(\d{5})(?:-\d{4})?\b/);
  if (m && VALID_ABBR.has(m[1])) {
    out.state = m[1];
    out.zip = m[2];
    return out;
  }
  m = s.match(/\b(\d{5})(?:-\d{4})?\b/);
  if (m) out.zip = m[1];
  return out;
}

/** custom_fields keys are inconsistently cased and sometimes campaign-id-suffixed. */
export function pickCustomField(customFields, candidates) {
  if (!customFields || typeof customFields !== 'object') return null;
  const entries = Object.entries(customFields);
  const lowered = entries.map(([k, v]) => [k.toLowerCase(), v]);
  for (const want of candidates) {
    const w = want.toLowerCase();
    const exact = lowered.find(([k]) => k === w);
    if (exact && exact[1] != null && String(exact[1]).trim() !== '') return String(exact[1]).trim();
  }
  // "informalIndustry_2018725" style variants
  for (const want of candidates) {
    const w = want.toLowerCase();
    const pref = lowered.find(([k, v]) => k.startsWith(w) && v != null && String(v).trim() !== '');
    if (pref) return String(pref[1]).trim();
  }
  return null;
}

export const INDUSTRY_FIELDS = ['informalIndustry', 'businessIndustry', 'Industry', 'vertical', 'business_type', 'Category', 'businessDescription'];
export const CITY_FIELDS = ['informalAddress', 'city', 'City'];
export const ZIP_FIELDS = ['Zipcode', 'zipcode', 'zip', 'postal_code'];
export const STATE_FIELDS = ['state', 'State', 'Lead_State'];
export const ADDRESS_FIELDS = ['businessAddress', 'address', 'Street'];

/**
 * Resolve one lead's vertical + geo from its Smartlead payload and its campaign's
 * vertical. Lead-level industry text wins; campaign vertical is the fallback.
 */
export function classifyLead(lead, campaignVerticalSlug) {
  const cf = lead.custom_fields || {};
  const industryRaw = pickCustomField(cf, INDUSTRY_FIELDS);

  let slug = classifyText(industryRaw);
  let source = 'lead_industry';
  if (!slug) {
    slug = classifyText(lead.company_name);
    source = slug ? 'company_name' : source;
  }
  if (!slug && campaignVerticalSlug && campaignVerticalSlug !== UNKNOWN.slug) {
    slug = campaignVerticalSlug;
    source = 'campaign';
  }
  if (!slug) { slug = UNKNOWN.slug; source = 'none'; }

  const rawLocation = isPlaceholder(lead.location) ? null : lead.location;
  const geo = parseLocation(rawLocation || pickCustomField(cf, ADDRESS_FIELDS));
  if (!geo.city) geo.city = cleanCityGuess(pickCustomField(cf, CITY_FIELDS));
  if (!geo.zip) {
    const z = pickCustomField(cf, ZIP_FIELDS);
    if (z && /^\d{5}/.test(z.trim())) geo.zip = z.trim().slice(0, 5);
  }
  if (!geo.state) geo.state = toStateAbbr(pickCustomField(cf, STATE_FIELDS));

  return {
    vertical: slug,
    verticalLabel: verticalLabel(slug),
    verticalSource: source,
    industryRaw,
    locationRaw: rawLocation,
    ...geo,
  };
}
