"""Smart disposal guidance mapping for all supported EcoVision AI waste categories."""

from dataclasses import dataclass


@dataclass(frozen=True)
class DisposalGuideInfo:
    """Structured disposal guidance for a waste category."""

    category_name: str
    recycling_status: str
    is_recyclable: bool
    disposal_instructions: str
    preparation_steps: tuple[str, ...]
    environmental_impact: str
    safety_warnings: tuple[str, ...]
    suggested_bin: str


SUPPORTED_WASTE_CATEGORIES: tuple[str, ...] = (
    "plastic",
    "paper",
    "cardboard",
    "metal",
    "brown-glass",
    "green-glass",
    "white-glass",
    "biological",
    "battery",
    "clothes",
    "shoes",
    "trash",
)


DISPOSAL_GUIDES: dict[str, DisposalGuideInfo] = {
    "plastic": DisposalGuideInfo(
        category_name="Plastic",
        recycling_status="Recyclable (check resin code & local rules)",
        is_recyclable=True,
        disposal_instructions=(
            "Empty and rinse rigid plastic bottles, jugs, and tubs before placing them in "
            "recycling. Flexible plastic films, shopping bags, and foam packaging are usually "
            "not accepted in curbside bins and should go to store drop-offs or general waste "
            "depending on local rules."
        ),
        preparation_steps=(
            "Empty remaining liquids or food residue.",
            "Lightly rinse and shake dry to avoid contaminating paper in single-stream bins.",
            "Check the recycling symbol and local municipal list for accepted plastic types.",
        ),
        environmental_impact=(
            "Properly sorting clean rigid plastics supports material recovery and reduces "
            "plastic litter that can persist in waterways and ecosystems."
        ),
        safety_warnings=(
            "Do not recycle containers that held motor oil, pesticides, or hazardous chemicals "
            "in standard household bins.",
        ),
        suggested_bin="Plastic / Mixed Recycling Bin (for accepted rigid plastics)",
    ),
    "paper": DisposalGuideInfo(
        category_name="Paper",
        recycling_status="Recyclable (if clean and dry)",
        is_recyclable=True,
        disposal_instructions=(
            "Place clean, dry paper such as office paper, newspapers, magazines, and envelopes "
            "into the paper or mixed recycling bin. Paper heavily soiled with food grease, oil, "
            "or paint cannot be recycled and should be composted or placed in general waste."
        ),
        preparation_steps=(
            "Keep paper clean and dry before sorting.",
            "Remove plastic wrappers, foil, or large non-paper bindings when possible.",
            "Flatten sheets and avoid shredding unless your local program accepts shredded paper.",
        ),
        environmental_impact=(
            "Recycling clean paper allows wood fibers to be reused in new paper products and "
            "helps reduce demand for virgin timber and landfill space."
        ),
        safety_warnings=(
            "Remove sensitive personal documents for secure shredding before disposal if needed.",
        ),
        suggested_bin="Paper / Mixed Recycling Bin",
    ),
    "cardboard": DisposalGuideInfo(
        category_name="Cardboard",
        recycling_status="Recyclable (if clean and flattened)",
        is_recyclable=True,
        disposal_instructions=(
            "Flatten corrugated cardboard boxes and remove plastic air pillows, foam inserts, "
            "and excess packing tape before placing in recycling. Keep cardboard dry; heavily "
            "grease-soaked sections (such as oily pizza box bottoms) should be composted or "
            "placed in general waste."
        ),
        preparation_steps=(
            "Break down and flatten boxes completely to save collection space.",
            "Remove plastic bags, bubble wrap, and polystyrene inserts.",
            "Tear away food-stained portions and recycle only clean, dry cardboard.",
        ),
        environmental_impact=(
            "Clean cardboard fibers are widely recovered by paper mills, reducing solid waste "
            "volume and supporting circular packaging reuse."
        ),
        safety_warnings=(
            "Use caution with box cutters and remove large metal staples when breaking down heavy boxes.",
        ),
        suggested_bin="Cardboard / Paper Recycling Bin",
    ),
    "metal": DisposalGuideInfo(
        category_name="Metal",
        recycling_status="Recyclable (household cans & clean metal packaging)",
        is_recyclable=True,
        disposal_instructions=(
            "Empty and lightly rinse aluminum or steel food and beverage cans before placing "
            "them in the metal or mixed recycling bin. Pressurized cylinders, lithium-containing "
            "items, and scrap electronics must not go in standard curbside bins."
        ),
        preparation_steps=(
            "Empty contents completely and give cans a quick rinse.",
            "Leave detached sharp tin lids tucked safely inside the can or follow local lid rules.",
            "Check local guidelines before recycling aluminum foil or empty aerosol cans.",
        ),
        environmental_impact=(
            "Metals like aluminum and steel can be re-melted repeatedly without losing structural "
            "quality, reducing the need for primary ore mining."
        ),
        safety_warnings=(
            "Watch for sharp edges on opened food tins and never crush or puncture pressurized containers.",
        ),
        suggested_bin="Metal / Mixed Recycling Bin",
    ),
    "brown-glass": DisposalGuideInfo(
        category_name="Glass (Brown)",
        recycling_status="Recyclable (bottles & jars where locally accepted)",
        is_recyclable=True,
        disposal_instructions=(
            "Empty and rinse brown glass bottles or jars, remove caps or lids, and place in "
            "glass or mixed recycling if your municipality accepts glass curbside. Acceptance "
            "varies by locality, and non-container glass such as ceramics or mirrors is not accepted."
        ),
        preparation_steps=(
            "Empty and rinse bottles or jars.",
            "Remove metal or plastic caps and sort them according to local rules.",
            "Place intact bottles gently in the glass bin; never mix in ceramics or window glass.",
        ),
        environmental_impact=(
            "Sorting container glass by color helps glass recyclers produce new bottles while "
            "conserving raw silica sand and reducing landfill bulk."
        ),
        safety_warnings=(
            "If glass is broken, wear thick gloves, sweep fragments carefully, and wrap shards "
            "in cardboard or a puncture-resistant box labeled 'Broken Glass'. Check local rules—most "
            "curbside programs do not accept loose broken glass.",
        ),
        suggested_bin="Glass / Mixed Recycling Bin (or local glass drop-off)",
    ),
    "green-glass": DisposalGuideInfo(
        category_name="Glass (Green)",
        recycling_status="Recyclable (bottles & jars where locally accepted)",
        is_recyclable=True,
        disposal_instructions=(
            "Empty and rinse green glass bottles or jars, remove lids, and place in glass or "
            "mixed recycling where local programs accept glass. Not every local recycling service "
            "accepts curbside glass, and ceramics, Pyrex, or drinking glasses must stay out."
        ),
        preparation_steps=(
            "Empty and rinse glass containers.",
            "Remove corks, metal caps, or plastic lids.",
            "Keep container glass separate from mirrors, light bulbs, and heat-resistant cookware.",
        ),
        environmental_impact=(
            "Clean container glass can be remelted into new bottles when kept free of ceramic "
            "and heat-treated glass contaminants."
        ),
        safety_warnings=(
            "Handle broken glass with gloves; wrap sharp shards securely in thick newspaper or "
            "cardboard and label before disposal, as loose broken glass injures sorting workers.",
        ),
        suggested_bin="Glass / Mixed Recycling Bin (or local glass drop-off)",
    ),
    "white-glass": DisposalGuideInfo(
        category_name="Glass (Clear)",
        recycling_status="Recyclable (bottles & jars where locally accepted)",
        is_recyclable=True,
        disposal_instructions=(
            "Empty and rinse clear glass bottles or jars, remove lids, and place in glass or "
            "mixed recycling if accepted by your local program. Local acceptance varies, and "
            "window panes, drinking glasses, ceramics, and light bulbs are not curbside recyclable."
        ),
        preparation_steps=(
            "Empty and rinse jars or bottles.",
            "Remove metal or plastic lids and dispose of or recycle lids per local rules.",
            "Verify whether your municipality collects glass curbside or uses drop-off igloos.",
        ),
        environmental_impact=(
            "Clear container glass is valuable for producing new food and beverage jars when "
            "kept uncontaminated by ceramics or non-container glass."
        ),
        safety_warnings=(
            "Never put loose broken glass into recycling bags. Sweep shards wearing gloves, seal "
            "in a rigid labeled box, and follow local municipal broken-glass instructions.",
        ),
        suggested_bin="Glass / Mixed Recycling Bin (or local glass drop-off)",
    ),
    "glass": DisposalGuideInfo(
        category_name="Glass",
        recycling_status="Recyclable (bottles & jars where locally accepted)",
        is_recyclable=True,
        disposal_instructions=(
            "Empty and rinse glass bottles or jars, remove lids, and check local recycling rules, "
            "as not every municipality accepts glass in curbside bins. Do not include mirrors, "
            "ceramics, drinking glasses, or window glass."
        ),
        preparation_steps=(
            "Empty and rinse food or beverage jars.",
            "Remove caps and lids before sorting.",
            "Keep non-container glass separate.",
        ),
        environmental_impact=(
            "Properly sorted container glass supports bottle-to-bottle recycling and keeps heavy "
            "inert material out of landfills."
        ),
        safety_warnings=(
            "Wrap broken glass securely in cardboard or puncture-resistant packaging and label it "
            "clearly; check local rules instead of placing loose shards in recycling.",
        ),
        suggested_bin="Glass / Mixed Recycling Bin (or local glass drop-off)",
    ),
    "biological": DisposalGuideInfo(
        category_name="Organic / Biological Waste",
        recycling_status="Compostable / Organic (Not Curbside Recyclable)",
        is_recyclable=False,
        disposal_instructions=(
            "Do not place food scraps or organic waste into recycling bins, as moisture and food "
            "spoil paper and plastic recyclables. Compost fruit/vegetable scraps, coffee grounds, "
            "and yard trimmings in a home compost pile or municipal green/organics bin where "
            "available; otherwise place in general waste."
        ),
        preparation_steps=(
            "Remove plastic stickers, twist ties, and non-compostable packaging.",
            "In home compost, balance wet 'greens' (food scraps) with dry 'browns' (leaves, shredded paper).",
            "Keep meat, dairy, and oils out of basic backyard compost unless using a municipal organics program.",
        ),
        environmental_impact=(
            "Composting organic waste turns nutrients into useful soil amendment and reduces "
            "methane-producing organic matter sent to landfills."
        ),
        safety_warnings=(
            "Wash hands after handling spoiled food waste and keep compost bins covered to deter pests.",
        ),
        suggested_bin="Green / Organics Compost Bin (or Home Compost)",
    ),
    "battery": DisposalGuideInfo(
        category_name="Battery (Hazardous / E-Waste)",
        recycling_status="Hazardous Waste (Not Curbside Recyclable)",
        is_recyclable=False,
        disposal_instructions=(
            "Batteries are hazardous waste and must NEVER be placed in ordinary household trash "
            "or curbside recycling bins. Bring spent household, rechargeable, button-cell, or "
            "lithium-ion batteries to an authorized battery collection bin or municipal e-waste / "
            "household hazardous waste drop-off point."
        ),
        preparation_steps=(
            "Keep batteries intact and store them in a cool, dry non-metal container away from heat.",
            "Cover exposed terminals on lithium, 9V, or button-cell batteries with non-conductive tape.",
            "Drop them off at an authorized retail battery kiosk, e-waste event, or hazardous waste center.",
        ),
        environmental_impact=(
            "Dedicated battery collection prevents toxic heavy metals and electrolytes from "
            "leaching into soil and groundwater and allows valuable metals to be safely recovered."
        ),
        safety_warnings=(
            "HAZARD: Never open, puncture, crush, disassemble, short-circuit, or burn batteries.",
            "Do not dispose of batteries in ordinary household garbage or recycling trucks, where "
            "compression can ignite lithium batteries.",
            "If a battery is swollen, leaking, or damaged, avoid bare-skin contact and isolate it "
            "in a non-flammable container for hazardous waste drop-off.",
        ),
        suggested_bin="Authorized Battery / E-Waste / Hazardous Waste Collection Point",
    ),
    "clothes": DisposalGuideInfo(
        category_name="Textiles / Clothing",
        recycling_status="Reuse / Textile Collection (Not Curbside Recyclable)",
        is_recyclable=False,
        disposal_instructions=(
            "Do not place clothing or fabric in curbside single-stream recycling bins, because "
            "textiles tangle mechanical sorting equipment. Reuse or donate clean, wearable clothes "
            "to local charities or thrift stores, and take worn or torn textiles to a dedicated "
            "textile recycling drop-off where available."
        ),
        preparation_steps=(
            "Ensure garments are clean, dry, and free of mold or hazardous stains before donating.",
            "Separate wearable clothing (for donation/reuse) from damaged fabric (for textile recycling).",
            "Place textiles in tied bags if required by your local textile drop-off bin.",
        ),
        environmental_impact=(
            "Extending garment life through reuse, repair, or textile collection reduces landfill "
            "waste and lowers demand for newly manufactured fabrics."
        ),
        safety_warnings=(
            "Wet, mildewed, or oil-soaked rags should not be donated and may pose spontaneous "
            "heating risks if soaked with flammable solvents.",
        ),
        suggested_bin="Donation Center / Textile Recycling Drop-Off",
    ),
    "shoes": DisposalGuideInfo(
        category_name="Footwear / Shoes",
        recycling_status="Reuse / Specialty Collection (Not Curbside Recyclable)",
        is_recyclable=False,
        disposal_instructions=(
            "Shoes are made of mixed materials and must not be placed in curbside recycling bins. "
            "Donate clean, wearable pairs to community charities, use a dedicated footwear reuse "
            "or recycling collection program, or dispose of unusable pairs in general waste."
        ),
        preparation_steps=(
            "Clean off heavy mud and pair matching shoes together by tying laces or banding them.",
            "Donate pairs that are still wearable and structurally sound.",
            "Check local athletic-shoe take-back or textile bins before using general waste.",
        ),
        environmental_impact=(
            "Donating or recycling footwear extends product usefulness and keeps synthetic soles "
            "and mixed materials out of landfills longer."
        ),
        safety_warnings=(
            "Do not place shoes in curbside recycling machinery, where laces and soles cause jams.",
        ),
        suggested_bin="Shoe Donation / Specialty Footwear Drop-Off (or General Waste if unusable)",
    ),
    "trash": DisposalGuideInfo(
        category_name="General Trash",
        recycling_status="Non-Recyclable (General Waste)",
        is_recyclable=False,
        disposal_instructions=(
            "This item appears to belong in general residual waste rather than curbside recycling. "
            "Because local disposal rules vary by municipality, check local waste guidelines if "
            "the item contains electronics, batteries, chemicals, or special packaging."
        ),
        preparation_steps=(
            "Confirm the item is not hazardous (no batteries, electronics, or chemicals).",
            "Check local municipal sorting rules in case specialty drop-off exists in your area.",
            "Bag securely and place in the general waste bin to prevent recycling contamination.",
        ),
        environmental_impact=(
            "Keeping non-recyclable items out of recycling bins prevents contamination that can "
            "cause entire batches of recyclables to be rejected."
        ),
        safety_warnings=(
            "Local disposal rules may vary; never mix batteries, sharp objects, or household "
            "hazardous chemicals into unprotected trash bags.",
        ),
        suggested_bin="General / Landfill Waste Bin",
    ),
}


def get_disposal_guide(
    raw_label: str,
    *,
    is_confident: bool = True,
    confidence: float | None = None,
    closest_category_name: str | None = None,
) -> DisposalGuideInfo:
    """Return structured disposal guidance for a model label or uncertain prediction."""
    normalized = raw_label.strip().lower()
    base_guide = DISPOSAL_GUIDES.get(normalized)

    if base_guide is None:
        readable = normalized.replace("-", " ").replace("_", " ").title() or "Unknown"
        base_guide = DisposalGuideInfo(
            category_name=readable,
            recycling_status="Verification Required",
            is_recyclable=False,
            disposal_instructions=(
                f"Classified as '{readable}'. Local disposal rules may vary—verify your "
                "municipal waste sorting guide before placing this item in recycling."
            ),
            preparation_steps=(
                "Inspect material labels or recycling symbols on the item.",
                "Check local municipal guidelines before sorting.",
            ),
            environmental_impact=(
                "Verifying unknown items before sorting helps avoid contaminating recyclable streams."
            ),
            safety_warnings=(
                "Treat unrecognized electronics, pressurized containers, or chemicals with caution.",
            ),
            suggested_bin="Verify Locally Before Sorting",
        )

    if not is_confident:
        conf_text = f"{confidence:.1%}" if confidence is not None else "low"
        match_name = closest_category_name or base_guide.category_name
        return DisposalGuideInfo(
            category_name=f"Uncertain (closest match: {match_name})",
            recycling_status="Uncertain — Verification Required",
            is_recyclable=False,
            disposal_instructions=(
                f"Uncertain classification ({conf_text} confidence). The closest visual match "
                f"was {match_name}, which is not guaranteed. Please retake a clearer, well-lit "
                "photo of a single item on a plain background or verify local recycling rules "
                "before sorting."
            ),
            preparation_steps=(
                "Place a single waste item in bright, even lighting against a plain background.",
                "Retake the photo closer to the item, or inspect packaging labels manually.",
                "Consult local municipal sorting guidelines before placing in a recycling bin.",
            ),
            environmental_impact=(
                "Avoiding guesswork when sorting prevents non-recyclable items from contaminating "
                "clean recycling batches."
            ),
            safety_warnings=(
                "Do not place uncertain items—especially potential batteries, electronics, or "
                "broken glass—into standard recycling or unprotected household trash.",
            ),
            suggested_bin="Verify Manually Before Sorting",
        )

    return base_guide
