"""Seed the RepairLoop MongoDB database with the illustrative sample dataset.

Usage (from the backend folder, with the virtual environment activated):

    python -m app.seed            # insert sample data (skips if already present)
    python -m app.seed --reset    # drop the three collections first
"""

import argparse
from datetime import datetime, timezone

from bson import ObjectId

from .database import (
    create_indexes,
    lifecycle_events_collection,
    products_collection,
    repair_events_collection,
)

PRODUCTS = [
    (
        "651a1b2c3d4e5f6a7b8c9d01",
        {
            "serial_number": "SN-LPT-2024-0042",
            "brand": "ThinkClean",
            "model": "EcoBook 14",
            "category": "Laptop",
            "specifications": {
                "processor": "Quad-Core Intel i5 2.4GHz",
                "ram": "16 GB DDR4",
                "storage": "512 GB NVMe SSD",
                "other": '54 Wh Battery, 14" FHD IPS display',
            },
            "purchase_date": datetime(2023, 1, 15, tzinfo=timezone.utc),
            "current_status": "Active",
            "created_at": datetime(2023, 1, 15, 10, 0, tzinfo=timezone.utc),
        },
    ),
    (
        "651a1b2c3d4e5f6a7b8c9d02",
        {
            "serial_number": "SN-MON-2023-0118",
            "brand": "EcoDisplay",
            "model": "ProView 27",
            "category": "Monitor",
            "specifications": {
                "processor": "Integrated Display Engine",
                "ram": "N/A",
                "storage": "N/A",
                "other": '27" QHD (2560x1440), 75Hz, USB-C 65W PD',
            },
            "purchase_date": datetime(2023, 3, 20, tzinfo=timezone.utc),
            "current_status": "Active",
            "created_at": datetime(2023, 3, 20, 11, 30, tzinfo=timezone.utc),
        },
    ),
    (
        "651a1b2c3d4e5f6a7b8c9d03",
        {
            "serial_number": "SN-PHN-2023-0401",
            "brand": "CircularTech",
            "model": "SmartPhone X Eco",
            "category": "Smartphone",
            "specifications": {
                "processor": "Octa-Core ARM Cortex",
                "ram": "8 GB LPDDR5",
                "storage": "128 GB UFS 3.1",
                "other": '4500 mAh Modular Battery, 6.1" OLED',
            },
            "purchase_date": datetime(2023, 5, 10, tzinfo=timezone.utc),
            "current_status": "Refurbished",
            "created_at": datetime(2023, 5, 10, 9, 15, tzinfo=timezone.utc),
        },
    ),
    (
        "651a1b2c3d4e5f6a7b8c9d04",
        {
            "serial_number": "SN-DSK-2022-0312",
            "brand": "GreenCompute",
            "model": "OptiDesk Mini PC",
            "category": "Desktop",
            "specifications": {
                "processor": "Hexa-Core AMD Ryzen 5",
                "ram": "16 GB DDR4",
                "storage": "1 TB NVMe SSD",
                "other": "Ultra-small form factor, 65W External PSU",
            },
            "purchase_date": datetime(2022, 8, 14, tzinfo=timezone.utc),
            "current_status": "Under Repair",
            "created_at": datetime(2022, 8, 14, 14, 20, tzinfo=timezone.utc),
        },
    ),
    (
        "651a1b2c3d4e5f6a7b8c9d05",
        {
            "serial_number": "SN-TAB-2023-0095",
            "brand": "ModularSlate",
            "model": "CircularTab 10",
            "category": "Tablet",
            "specifications": {
                "processor": "Octa-Core 2.0GHz",
                "ram": "6 GB RAM",
                "storage": "128 GB Flash",
                "other": '10.4" 2K Touchscreen, Stylus Support',
            },
            "purchase_date": datetime(2023, 7, 22, tzinfo=timezone.utc),
            "current_status": "Active",
            "created_at": datetime(2023, 7, 22, 16, 0, tzinfo=timezone.utc),
        },
    ),
    (
        "651a1b2c3d4e5f6a7b8c9d06",
        {
            "serial_number": "SN-PRN-2021-0067",
            "brand": "PrintLoop",
            "model": "OfficeLaser E-400",
            "category": "Printer",
            "specifications": {
                "processor": "Dedicated RISC Controller",
                "ram": "512 MB",
                "storage": "4 GB eMMC",
                "other": "Duplex Laser, Ethernet, Remanufactured Drum",
            },
            "purchase_date": datetime(2021, 11, 5, tzinfo=timezone.utc),
            "current_status": "Decommissioned",
            "created_at": datetime(2021, 11, 5, 13, 45, tzinfo=timezone.utc),
        },
    ),
    (
        "651a1b2c3d4e5f6a7b8c9d07",
        {
            "serial_number": "SN-LPT-2022-0019",
            "brand": "ThinkClean",
            "model": "CarbonLite 13",
            "category": "Laptop",
            "specifications": {
                "processor": "Intel Core i7-1165G7",
                "ram": "16 GB LPDDR4x",
                "storage": "512 GB SSD",
                "other": "Magnesium chassis, 48 Wh Battery",
            },
            "purchase_date": datetime(2022, 2, 18, tzinfo=timezone.utc),
            "current_status": "Refurbished",
            "created_at": datetime(2022, 2, 18, 10, 10, tzinfo=timezone.utc),
        },
    ),
    (
        "651a1b2c3d4e5f6a7b8c9d08",
        {
            "serial_number": "SN-AUD-2023-0210",
            "brand": "AcousticLoop",
            "model": "StudioClear ANC",
            "category": "Audio",
            "specifications": {
                "processor": "Digital DSP Dual Core",
                "ram": "N/A",
                "storage": "N/A",
                "other": "Replaceable ear cushions, 40mm Bio-cellulose driver",
            },
            "purchase_date": datetime(2023, 9, 1, tzinfo=timezone.utc),
            "current_status": "Active",
            "created_at": datetime(2023, 9, 1, 15, 30, tzinfo=timezone.utc),
        },
    ),
    (
        "651a1b2c3d4e5f6a7b8c9d09",
        {
            "serial_number": "SN-MON-2021-0033",
            "brand": "EcoDisplay",
            "model": "SlimView 24",
            "category": "Monitor",
            "specifications": {
                "processor": "Integrated Scalar",
                "ram": "N/A",
                "storage": "N/A",
                "other": '23.8" FHD 60Hz, VGA/HDMI, 24W Power',
            },
            "purchase_date": datetime(2021, 4, 12, tzinfo=timezone.utc),
            "current_status": "Recycled",
            "created_at": datetime(2021, 4, 12, 8, 0, tzinfo=timezone.utc),
        },
    ),
    (
        "651a1b2c3d4e5f6a7b8c9d10",
        {
            "serial_number": "SN-LPT-2024-0088",
            "brand": "ThinkClean",
            "model": "ThinkClean E14",
            "category": "Laptop",
            "specifications": {
                "processor": "AMD Ryzen 5 5625U",
                "ram": "8 GB DDR4 (Upgradable)",
                "storage": "256 GB SSD",
                "other": "57 Wh Battery, Spill-resistant keyboard",
            },
            "purchase_date": datetime(2024, 2, 14, tzinfo=timezone.utc),
            "current_status": "Under Repair",
            "created_at": datetime(2024, 2, 14, 11, 20, tzinfo=timezone.utc),
        },
    ),
]

REPAIRS = [
    (
        "651a2c3d4e5f6a7b8c9d0201",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d01"),
            "repair_date": datetime(2024, 3, 10, tzinfo=timezone.utc),
            "service_center": "Campus Electronics Repair Lab",
            "technician_name": "Alex Kumar",
            "fault_description": "Laptop battery drains in less than 30 minutes under normal workload",
            "diagnosis": "Severe chemical battery degradation; maximum hold capacity reduced to 42%",
            "parts_replaced": [
                {"part_name": "Replacement Battery Pack 54Wh", "part_number": "BAT-54WH-EB14", "cost": 3200.0}
            ],
            "labor_cost": 800.0,
            "total_cost": 4000.0,
            "outcome": "Successful",
        },
    ),
    (
        "651a2c3d4e5f6a7b8c9d0202",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d02"),
            "repair_date": datetime(2024, 2, 18, tzinfo=timezone.utc),
            "service_center": "Metro Display Care Center",
            "technician_name": "Priya Sharma",
            "fault_description": "Intermittent display flickering and loss of signal on USB-C input",
            "diagnosis": "Faulty USB-C Power Delivery controller capacitor on interface daughterboard",
            "parts_replaced": [
                {"part_name": "Interface I/O Daughterboard", "part_number": "IO-PV27-REV3", "cost": 2400.0}
            ],
            "labor_cost": 1100.0,
            "total_cost": 3500.0,
            "outcome": "Successful",
        },
    ),
    (
        "651a2c3d4e5f6a7b8c9d0203",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d03"),
            "repair_date": datetime(2024, 1, 25, tzinfo=timezone.utc),
            "service_center": "GreenTech Mobile Solutions",
            "technician_name": "Vikram Das",
            "fault_description": "Shattered front glass and unresponsive touch digitizer along lower half",
            "diagnosis": "Physical impact fracture of outer glass with severed digitizer ribbon cable",
            "parts_replaced": [
                {"part_name": '6.1" OLED Display Assembly', "part_number": "DSP-SPX-061", "cost": 4200.0},
                {"part_name": "Water-Resistant Adhesive Gasket", "part_number": "GSK-SPX-WT", "cost": 300.0},
            ],
            "labor_cost": 1500.0,
            "total_cost": 6000.0,
            "outcome": "Successful",
        },
    ),
    (
        "651a2c3d4e5f6a7b8c9d0204",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d04"),
            "repair_date": datetime(2024, 2, 5, tzinfo=timezone.utc),
            "service_center": "Campus IT Infrastructure Hub",
            "technician_name": "Rohan Mehta",
            "fault_description": "System fan runs at max RPM continuously; CPU thermal throttling observed",
            "diagnosis": "Blower fan sleeve bearing seized and thermal compound completely desiccated",
            "parts_replaced": [
                {"part_name": "Brushless Radial Cooling Fan", "part_number": "FAN-ODSK-65W", "cost": 950.0},
                {"part_name": "High-Conductivity Thermal Compound", "part_number": "TP-ARCTIC-4G", "cost": 250.0},
            ],
            "labor_cost": 600.0,
            "total_cost": 1800.0,
            "outcome": "Successful",
        },
    ),
    (
        "651a2c3d4e5f6a7b8c9d0205",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d05"),
            "repair_date": datetime(2024, 3, 1, tzinfo=timezone.utc),
            "service_center": "GreenTech Mobile Solutions",
            "technician_name": "Vikram Das",
            "fault_description": "Touchscreen intermittently registers ghost inputs along the left border",
            "diagnosis": "Perimeter substrate micro-fracture; digitizer recalibrated with remaining dead zone",
            "parts_replaced": [],
            "labor_cost": 1200.0,
            "total_cost": 1200.0,
            "outcome": "Partial",
        },
    ),
    (
        "651a2c3d4e5f6a7b8c9d0206",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d06"),
            "repair_date": datetime(2023, 12, 14, tzinfo=timezone.utc),
            "service_center": "Allied Office Automation",
            "technician_name": "Suresh Patil",
            "fault_description": "Frequent paper jam error 13.02 accompanied by mechanical grinding sound",
            "diagnosis": "Pick-up roller rubber hardened and worn smooth; primary drive gear teeth stripped",
            "parts_replaced": [
                {"part_name": "Paper Pick-up Roller Kit", "part_number": "RLR-PRN-400", "cost": 850.0},
                {"part_name": "Intermediate Drive Gear 28T", "part_number": "GR-PRN-28T", "cost": 450.0},
            ],
            "labor_cost": 900.0,
            "total_cost": 2200.0,
            "outcome": "Successful",
        },
    ),
    (
        "651a2c3d4e5f6a7b8c9d0207",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d07"),
            "repair_date": datetime(2023, 11, 20, tzinfo=timezone.utc),
            "service_center": "Campus Electronics Repair Lab",
            "technician_name": "Alex Kumar",
            "fault_description": "Liquid spill on keyboard; spacebar and multiple letter keys non-functional",
            "diagnosis": "Key matrix shorted by dried mineral deposits; trackpad click mechanism sluggish",
            "parts_replaced": [
                {"part_name": "Replacement Backlit Keyboard Assembly", "part_number": "KB-CL13-BL", "cost": 2100.0}
            ],
            "labor_cost": 1400.0,
            "total_cost": 3500.0,
            "outcome": "Partial",
        },
    ),
    (
        "651a2c3d4e5f6a7b8c9d0208",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d08"),
            "repair_date": datetime(2024, 1, 12, tzinfo=timezone.utc),
            "service_center": "AudioLab Precision Acoustics",
            "technician_name": "Ananya Roy",
            "fault_description": "Right audio channel distorts heavily at low frequencies with buzzing",
            "diagnosis": "Detached voice coil on 40mm bio-cellulose dynamic transducer",
            "parts_replaced": [
                {"part_name": "40mm Bio-Cellulose Driver Unit", "part_number": "DRV-40MM-BIO", "cost": 1650.0}
            ],
            "labor_cost": 750.0,
            "total_cost": 2400.0,
            "outcome": "Successful",
        },
    ),
    (
        "651a2c3d4e5f6a7b8c9d0209",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d10"),
            "repair_date": datetime(2024, 2, 28, tzinfo=timezone.utc),
            "service_center": "Campus Electronics Repair Lab",
            "technician_name": "Alex Kumar",
            "fault_description": "Device completely dead following severe thunderstorm electrical surge",
            "diagnosis": "Catastrophic dielectric breakdown of motherboard multilayer PCB; SoC destroyed",
            "parts_replaced": [],
            "labor_cost": 500.0,
            "total_cost": 500.0,
            "outcome": "Unrepairable",
        },
    ),
]

LIFECYCLE_EVENTS = [
    (
        "651a3d4e5f6a7b8c9d030100",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d01"),
            "event_type": "Purchased",
            "event_date": datetime(2023, 1, 15, 10, 0, tzinfo=timezone.utc),
            "location": "Central IT Procurement Depot, Bangalore",
            "recorded_by": "Admin Store Manager",
            "notes": "Initial procurement and registry enrollment. Delivered with 3-year OEM commercial warranty.",
        },
    ),
    (
        "651a3d4e5f6a7b8c9d030200",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d01"),
            "event_type": "Ownership Transfer",
            "event_date": datetime(2023, 8, 10, 14, 30, tzinfo=timezone.utc),
            "location": "Computer Science Department, Block A",
            "recorded_by": "Ramesh Gupta (Asset Custodian)",
            "notes": "Assigned as primary faculty workstation for data science laboratory sessions.",
        },
    ),
    (
        "651a3d4e5f6a7b8c9d030300",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d01"),
            "event_type": "Refurbished",
            "event_date": datetime(2024, 3, 12, 9, 0, tzinfo=timezone.utc),
            "location": "Central Campus IT Depot",
            "recorded_by": "Alex Kumar (Lead Technician)",
            "notes": "Full diagnostic battery testing completed post-repair; certified with 95% battery health and reissued for student library kiosk pool.",
        },
    ),
    (
        "651a3d4e5f6a7b8c9d030400",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d02"),
            "event_type": "Purchased",
            "event_date": datetime(2023, 3, 20, 11, 30, tzinfo=timezone.utc),
            "location": "Central IT Procurement Depot, Bangalore",
            "recorded_by": "Admin Store Manager",
            "notes": "Acquired for high-resolution graphics and visualization cluster workstation.",
        },
    ),
    (
        "651a3d4e5f6a7b8c9d030500",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d02"),
            "event_type": "Ownership Transfer",
            "event_date": datetime(2023, 9, 5, 16, 0, tzinfo=timezone.utc),
            "location": "Digital Media Studio, Floor 3",
            "recorded_by": "Priya Sharma (Media Tech)",
            "notes": "Custody transferred from general IT storage to active multimedia authoring studio.",
        },
    ),
    (
        "651a3d4e5f6a7b8c9d030600",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d03"),
            "event_type": "Purchased",
            "event_date": datetime(2023, 5, 10, 9, 15, tzinfo=timezone.utc),
            "location": "Campus Mobile Device Store",
            "recorded_by": "Logistics Lead",
            "notes": "Purchased as a field inspection pilot unit emphasizing modular repairability.",
        },
    ),
    (
        "651a3d4e5f6a7b8c9d030700",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d03"),
            "event_type": "Ownership Transfer",
            "event_date": datetime(2023, 11, 15, 11, 0, tzinfo=timezone.utc),
            "location": "Environmental Sciences Field Research Cell",
            "recorded_by": "Anita Nair (Research Coord)",
            "notes": "Reassigned for biodiversity telemetry logging and campus carbon footprint sensor mapping.",
        },
    ),
    (
        "651a3d4e5f6a7b8c9d030800",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d03"),
            "event_type": "Refurbished",
            "event_date": datetime(2024, 1, 28, 15, 45, tzinfo=timezone.utc),
            "location": "GreenTech Mobile Lab",
            "recorded_by": "Vikram Das (Service Specialist)",
            "notes": "OLED screen and perimeter gasket replaced; water-tight integrity verified. Cleared for secondary field deployment.",
        },
    ),
    (
        "651a3d4e5f6a7b8c9d030900",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d06"),
            "event_type": "Purchased",
            "event_date": datetime(2021, 11, 5, 13, 45, tzinfo=timezone.utc),
            "location": "Allied Office Supplies Distributors",
            "recorded_by": "Procurement Officer",
            "notes": "High-throughput duplex departmental printer installed in administrative hub.",
        },
    ),
    (
        "651a3d4e5f6a7b8c9d031000",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d06"),
            "event_type": "Ownership Transfer",
            "event_date": datetime(2022, 6, 20, 10, 0, tzinfo=timezone.utc),
            "location": "Student Affairs Administrative Office",
            "recorded_by": "Kavita Rao (Admin Supervisor)",
            "notes": "Shifted from academic dean office to student service counter.",
        },
    ),
    (
        "651a3d4e5f6a7b8c9d031100",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d06"),
            "event_type": "Decommissioned",
            "event_date": datetime(2024, 1, 10, 14, 15, tzinfo=timezone.utc),
            "location": "E-Waste Consolidation Warehouse",
            "recorded_by": "Suresh Patil (Hardware Auditor)",
            "notes": "Exceeded maximum designed print cycle duty limit (250,000 pages). Decommissioned from fleet with components tagged for harvesting.",
        },
    ),
    (
        "651a3d4e5f6a7b8c9d031200",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d07"),
            "event_type": "Purchased",
            "event_date": datetime(2022, 2, 18, 10, 10, tzinfo=timezone.utc),
            "location": "Direct Enterprise Channel, Pune",
            "recorded_by": "Admin Store Manager",
            "notes": "Enrolled in executive mobility program with magnesium alloy chassis specification.",
        },
    ),
    (
        "651a3d4e5f6a7b8c9d031300",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d07"),
            "event_type": "Ownership Transfer",
            "event_date": datetime(2023, 4, 5, 9, 30, tzinfo=timezone.utc),
            "location": "Digital Library Terminal 4",
            "recorded_by": "Sunil Verma (Librarian)",
            "notes": "Reassigned from executive loaner inventory to digital reference reading room.",
        },
    ),
    (
        "651a3d4e5f6a7b8c9d031400",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d07"),
            "event_type": "Refurbished",
            "event_date": datetime(2023, 11, 25, 17, 0, tzinfo=timezone.utc),
            "location": "Campus Electronics Repair Lab",
            "recorded_by": "Alex Kumar (Lead Technician)",
            "notes": "Spill-damaged keyboard assembly replaced. Ultrasonic cleaning applied to motherboard and keyboard membrane.",
        },
    ),
    (
        "651a3d4e5f6a7b8c9d031500",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d09"),
            "event_type": "Purchased",
            "event_date": datetime(2021, 4, 12, 8, 0, tzinfo=timezone.utc),
            "location": "DisplayTech Distributors, Bangalore",
            "recorded_by": "Admin Store Manager",
            "notes": "Standard 24-inch desk monitor deployed for faculty office desk.",
        },
    ),
    (
        "651a3d4e5f6a7b8c9d031600",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d09"),
            "event_type": "Decommissioned",
            "event_date": datetime(2023, 10, 15, 12, 0, tzinfo=timezone.utc),
            "location": "Campus Resource Recovery Bay",
            "recorded_by": "Rohan Mehta (Facilities Lead)",
            "notes": "Backlight inverter burned out after 7,500 active power-on hours. Removed from active equipment roster.",
        },
    ),
    (
        "651a3d4e5f6a7b8c9d031700",
        {
            "product_id": ObjectId("651a1b2c3d4e5f6a7b8c9d09"),
            "event_type": "Recycled",
            "event_date": datetime(2024, 2, 20, 11, 0, tzinfo=timezone.utc),
            "location": "EcoRecover Certified E-Waste Facility",
            "recorded_by": "GreenRecycle Logistics Partner",
            "notes": "Sent to certified recycler for non-ferrous copper recovery, shredded PCB metals extraction, and safe glass treatment adhering to SDG 12.5.",
        },
    ),
]


def seed(reset: bool = False) -> dict[str, int]:
    """Insert the sample dataset and return inserted document counts."""
    create_indexes()

    if reset:
        products_collection.delete_many({})
        repair_events_collection.delete_many({})
        lifecycle_events_collection.delete_many({})

    if products_collection.count_documents({}) > 0:
        return {
            "products": 0,
            "repair_events": 0,
            "lifecycle_events": 0,
            "skipped": True,
        }

    products_collection.insert_many(
        [{"_id": ObjectId(pid), **document} for pid, document in PRODUCTS]
    )
    repair_events_collection.insert_many(
        [{"_id": ObjectId(rid), **document} for rid, document in REPAIRS]
    )
    lifecycle_events_collection.insert_many(
        [{"_id": ObjectId(eid), **document} for eid, document in LIFECYCLE_EVENTS]
    )

    return {
        "products": len(PRODUCTS),
        "repair_events": len(REPAIRS),
        "lifecycle_events": len(LIFECYCLE_EVENTS),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed the RepairLoop MongoDB database.")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Drop existing documents from the three collections before seeding.",
    )
    args = parser.parse_args()

    counts = seed(reset=args.reset)
    if counts.get("skipped"):
        print("products collection is not empty - nothing inserted (use --reset to reseed).")
    else:
        print(
            "Seeded "
            f"{counts['products']} products, "
            f"{counts['repair_events']} repair events and "
            f"{counts['lifecycle_events']} lifecycle events."
        )


if __name__ == "__main__":
    main()
