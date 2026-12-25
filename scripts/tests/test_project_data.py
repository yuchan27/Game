"""Negative cases for cross-file validation; operate on in-memory data only."""
import copy
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("project_data", ROOT / "scripts/tools/validate_project_data.py")
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)


class ProjectDataTests(unittest.TestCase):
    def setUp(self):
        self.docs = {
            key: json.loads((ROOT / path).read_text(encoding="utf-8"))
            for key, path in validator.DOCUMENTS.items()
        }

    def test_current_data(self):
        self.assertEqual(validator.validate_data(self.docs), [])

    def test_unknown_route_enemy(self):
        self.docs["routes"]["routes"]["scrap_highway"]["enemy_mix"].append("missing_enemy")
        self.assertTrue(any("unknown id missing_enemy" in x for x in validator.validate_data(self.docs)))

    def test_missing_equipment_art(self):
        self.docs["items"]["equipment"]["rust_blade"]["icon_asset_id"] = "missing_icon"
        self.assertTrue(any("unknown asset missing_icon" in x for x in validator.validate_data(self.docs)))

    def test_duplicate_quest_id(self):
        quests = self.docs["quests"]["quests"]
        quests.append(copy.deepcopy(quests[0]))
        self.assertTrue(any("quests ids must be unique" in x for x in validator.validate_data(self.docs)))

    def test_negative_recipe_quantity(self):
        self.docs["recipes"]["recipes"][0]["cost"]["scrap"] = -1
        self.assertTrue(any("quantity must be a positive integer" in x for x in validator.validate_data(self.docs)))

    def test_unsupported_objective_counter(self):
        self.docs["quests"]["quests"][0]["objectives"][0]["counter"] = "typo_boss"
        self.assertTrue(any("unsupported objective counter" in x for x in validator.validate_data(self.docs)))

    def test_malformed_nested_structure(self):
        self.docs["items"]["equipment"]["rust_blade"] = []
        self.assertTrue(any("must be an object" in x for x in validator.validate_data(self.docs)))

    def test_footprint_outside_source_canvas(self):
        self.docs["art"]["assets"]["prop_highway_bus"]["collision_footprint"] = [0.8, 0.8, 0.4, 0.4]
        self.assertTrue(any("collision_footprint" in x for x in validator.validate_data(self.docs)))

    def test_story_discovery_must_reference_a_real_event(self):
        objective = next(
            row for row in self.docs["quests"]["quests"][0]["objectives"]
            if row["type"] == "discover"
        )
        objective["event"] = "missing_story_event"
        self.assertTrue(any("discovery must reference a story event" in x for x in validator.validate_data(self.docs)))

    def test_story_discovery_route_must_match_event_and_quest(self):
        objective = next(
            row for row in self.docs["quests"]["quests"][0]["objectives"]
            if row["type"] == "discover"
        )
        objective["route"] = "toxic_marsh"
        self.assertTrue(any("discovery route must match" in x for x in validator.validate_data(self.docs)))

    def test_story_event_route_is_bound_to_its_campaign_route(self):
        event = next(
            row for row in self.docs["events"]["events"]
            if row["id"] == "story_scrap_manifest"
        )
        event["route"] = "toxic_marsh"
        self.assertTrue(any("event is assigned to the wrong route" in x for x in validator.validate_data(self.docs)))

    def test_story_event_cannot_grant_a_direct_reward(self):
        event = next(
            row for row in self.docs["events"]["events"]
            if row["id"] == "story_scrap_manifest"
        )
        event["reward"] = {"ammo": 1}
        self.assertTrue(any("story events must not grant a direct reward" in x for x in validator.validate_data(self.docs)))

    def test_factory_blackbox_spells_out_the_water_allocation(self):
        event = next(
            row for row in self.docs["events"]["events"]
            if row["id"] == "story_factory_blackbox"
        )
        self.assertIn("關五閘", event["description"])
        self.assertIn("外圍六地暫且斷水", event["description"])
        self.assertIn("穢退之日重開", event["description"])
        self.assertNotIn("保護壓力", event["description"])

    def test_story_chapters_must_be_unique_and_complete(self):
        event = next(
            row for row in self.docs["events"]["events"]
            if row["id"] == "story_facility_memory"
        )
        event["chapter"] = 5
        self.assertTrue(any("chapters must cover 1 through 6 exactly" in x for x in validator.validate_data(self.docs)))

    def test_story_prerequisite_reference_must_exist(self):
        quest = next(
            row for row in self.docs["quests"]["quests"]
            if row["id"] == "facility_memory"
        )
        quest["prerequisites"] = ["missing_quest"]
        self.assertTrue(any("unknown prerequisite missing_quest" in x for x in validator.validate_data(self.docs)))

    def test_story_prerequisites_must_be_acyclic(self):
        metropolis = next(
            row for row in self.docs["quests"]["quests"]
            if row["id"] == "metropolis_archive"
        )
        metropolis["prerequisites"] = ["facility_memory"]
        self.assertTrue(any("prerequisites contain a cycle" in x for x in validator.validate_data(self.docs)))

    def test_outer_campaign_quests_remain_open_order(self):
        quests = {row["id"]: row for row in self.docs["quests"]["quests"]}
        outer_quests = ["clear_scrap_route", "toxic_sample", "crystal_scar_recon", "old_factory_core"]
        for quest_id in outer_quests:
            self.assertEqual(quests[quest_id].get("prerequisites", []), [])
        self.assertEqual(quests["metropolis_archive"]["prerequisites"], outer_quests)
        self.assertEqual(quests["facility_memory"]["prerequisites"], ["metropolis_archive"])

    def test_order_free_story_followups_do_not_prescribe_a_sequence(self):
        events = {row["id"]: row for row in self.docs["events"]["events"]}
        for event_id in ["story_scrap_manifest", "story_marsh_ledger", "story_crystal_echo"]:
            self.assertNotRegex(events[event_id]["follow_up"], r"先完成|交付委託後|備妥防護後")

    def test_chapter_two_samples_do_not_reveal_optional_ledger_findings(self):
        quests = {row["id"]: row for row in self.docs["quests"]["quests"]}
        quest = quests["toxic_sample"]
        sample_text = "\n".join([
            quest["story_step"],
            quest["description"],
            quest["completion_text"],
            quest["campaign_completion_text"],
            json.dumps(quest["campaign_outings"], ensure_ascii=False),
        ])
        for claim in ["四十夜", "四十個夜", "偷偷", "放水的人"]:
            self.assertNotIn(claim, sample_text)
        self.assertIn("水帳", quest["description"])
        self.assertIn("讀不讀由你", quest["description"])

        ledger = next(row for row in self.docs["events"]["events"] if row["id"] == "story_marsh_ledger")
        discovery = next(
            row for row in quest["objectives"]
            if row["type"] == "discover" and row["event"] == ledger["id"]
        )
        self.assertTrue(discovery["optional"])
        self.assertIn("四十夜", ledger["revelation"])
        self.assertNotIn("聲音往北", quest["description"])
        self.assertIn("聲音往北", quest["completion_discovery_text"])

        claim_fragments = ["四十夜", "四十個夜", "關閘之後，有人"]
        optional_ledger_briefings = []
        for npc in self.docs["npcs"]["npcs"]:
            for line in npc.get("story_lines", []):
                discusses_chapter_two = (
                    line.get("requires_campaign_completed") == "toxic_sample"
                    or line.get("requires_active") == "toxic_sample"
                )
                if discusses_chapter_two:
                    self.assertFalse(any(claim in line["text"] for claim in claim_fragments), line["text"])
                    if "水站" in line["text"] and "帳" in line["text"]:
                        optional_ledger_briefings.append(line["text"])

        self.assertTrue(any("看不看隨你" in text for text in optional_ledger_briefings))
        self.assertTrue(any("能拿就拿" in text for text in optional_ledger_briefings))

    def test_free_order_quest_copy_does_not_assume_prior_optional_discoveries(self):
        quests = {row["id"]: row for row in self.docs["quests"]["quests"]}
        chapter_three = quests["crystal_scar_recon"]
        chapter_four = quests["old_factory_core"]
        chapter_three_copy = "\n".join([chapter_three["story_step"], chapter_three["description"]])
        chapter_four_copy = "\n".join([chapter_four["story_step"], chapter_four["description"]])

        self.assertNotIn("水站", chapter_three_copy)
        self.assertNotIn("偷偷放水", chapter_three_copy)
        self.assertNotIn("警鐘", chapter_three_copy)
        self.assertNotIn("回聲", chapter_four_copy)
        self.assertNotIn("水帳", chapter_four_copy)

    def test_outer_chapter_debrief_copy_respects_free_order(self):
        quests = {row["id"]: row for row in self.docs["quests"]["quests"]}
        chapter_three = quests["crystal_scar_recon"]
        chapter_four = quests["old_factory_core"]

        chapter_three_copy = "\n".join([
            chapter_three[field]
            for field in [
                "story_step", "description", "completion_text", "campaign_completion_text",
                "completion_discovery_text", "preparation_hint",
            ]
        ] + [outing["return_text"] for outing in chapter_three["campaign_outings"]])
        for stale_claim in [
            "下一步去不熄爐", "鐘還沒停", "先去沉鐘沼",
        ]:
            self.assertNotIn(stale_claim, chapter_three_copy)
        self.assertIn("[I]", chapter_three["preparation_hint"])

        chapter_four_copy = "\n".join([
            chapter_four[field]
            for field in [
                "completion_text", "campaign_completion_text", "completion_discovery_text",
                "preparation_hint",
            ]
        ] + [outing["return_text"] for outing in chapter_four["campaign_outings"]])
        for stale_claim in [
            "四樁都交了", "現在就去白塔",
        ]:
            self.assertNotIn(stale_claim, chapter_four_copy)
        self.assertIn("先把前四樁主線差事都交了", chapter_four["preparation_hint"])
        self.assertIn("進度看井約 [J]", chapter_four["preparation_hint"])

    def test_every_later_road_is_more_dangerous(self):
        roads = self.docs["routes"]["routes"]
        order = ["scrap_highway", "toxic_marsh", "crystal_scar", "old_factory", "ruined_metropolis", "underground_facility"]
        for field in ("hp", "damage"):
            values = [roads[road]["threat"][field] for road in order]
            self.assertEqual(values, sorted(set(values)), field)

    def test_player_text_belongs_to_the_dry_well_world(self):
        retired = ["R-17", "機體", "維修艙", "停機", "終端", "晶片", "廢鐵", "回收", "廢土", "複測", "都心", "避難所", "撤離", "巴士"]
        for name in ("quests", "npcs", "events"):
            text = json.dumps(self.docs[name], ensure_ascii=False)
            for term in retired:
                self.assertNotIn(term, text, f"{name}: {term}")

    def test_mandatory_story_discovery_is_explicit(self):
        quest = next(
            row for row in self.docs["quests"]["quests"]
            if row["id"] == "facility_memory"
        )
        objective = next(row for row in quest["objectives"] if row["type"] == "discover")
        objective["optional"] = True
        self.assertTrue(any("optional flag does not match campaign contract" in x for x in validator.validate_data(self.docs)))

    def test_expanded_routes_cannot_shrink_to_the_original_map(self):
        self.docs["routes"]["routes"]["scrap_highway"]["size_tiles"] = [180, 140]
        self.assertTrue(any("size_tiles must exceed" in x for x in validator.validate_data(self.docs)))

    def test_exploration_point_event_ids_must_be_unique_within_a_route(self):
        points = self.docs["routes"]["routes"]["scrap_highway"]["exploration_points"]
        points[1]["event"] = points[0]["event"]
        self.assertTrue(any("point event ids must be unique" in x for x in validator.validate_data(self.docs)))

    def test_exploration_points_cannot_reuse_story_events(self):
        self.docs["routes"]["routes"]["scrap_highway"]["exploration_points"][0]["event"] = "story_scrap_manifest"
        self.assertTrue(any("reference a non-story event" in x for x in validator.validate_data(self.docs)))

    def test_exploration_rewards_require_known_items_and_positive_amounts(self):
        self.docs["routes"]["routes"]["scrap_highway"]["exploration_points"][0]["reward"] = {"missing_reward": -1}
        errors = validator.validate_data(self.docs)
        self.assertTrue(any("unknown item missing_reward" in x for x in errors))
        self.assertTrue(any("quantity must be a positive integer" in x for x in errors))

    def test_exploration_guards_cannot_be_bosses(self):
        self.docs["routes"]["routes"]["scrap_highway"]["exploration_points"][0]["guards"][0] = "waste_titan"
        self.assertTrue(any("known non-boss enemy" in x for x in validator.validate_data(self.docs)))

    def test_exploration_paths_reject_zero_length_and_unreachable_rewards(self):
        route = self.docs["routes"]["routes"]["scrap_highway"]
        route["exploration_paths"][0][1] = copy.deepcopy(route["exploration_paths"][0][0])
        route["exploration_points"][0]["position"] = [0.31, 0.31]
        errors = validator.validate_data(self.docs)
        self.assertTrue(any("segments must be nonzero" in x for x in errors))
        self.assertTrue(any("reachable from an authored path" in x for x in errors))

    def test_exploration_reward_can_lie_on_a_diagonal_path(self):
        route = self.docs["routes"]["routes"]["scrap_highway"]
        route["exploration_paths"].append([[0.2, 0.2], [0.4, 0.4]])
        route["exploration_points"][0]["position"] = [0.3, 0.3]
        self.assertEqual(validator.validate_data(self.docs), [])

    def test_directional_rectangles_must_fit_the_recorded_png(self):
        self.docs["art"]["assets"]["player_r17"]["directional_rects"][0] = [1700, 0, 500, 500]
        self.assertTrue(any("source rectangle 0 must fit" in x for x in validator.validate_data(self.docs)))

    def test_directional_views_require_eight_distinct_rectangles(self):
        asset = self.docs["art"]["assets"]["player_r17"]
        asset["directional_rects"][1] = copy.deepcopy(asset["directional_rects"][0])
        errors = validator.validate_data(self.docs)
        self.assertTrue(any("source rectangles must be unique" in x for x in errors))
        asset["directional_rects"].pop()
        self.assertTrue(any("exactly eight source rectangles" in x for x in validator.validate_data(self.docs)))

    def test_directional_feet_stay_inside_their_source_rectangle(self):
        self.docs["art"]["assets"]["player_r17"]["directional_feet"][0] = [0, 0]
        self.assertTrue(any("foot anchor 0 must fit" in x for x in validator.validate_data(self.docs)))

    def test_runtime_directional_files_match_the_current_metadata(self):
        self.assertEqual(validator.validate_directional_files(self.docs["art"]["assets"], ROOT), [])

    def test_directional_runtime_path_must_exist_inside_assets(self):
        asset = self.docs["art"]["assets"]["player_r17"]
        asset["directional_body_path"] = "res://assets/sprites/player/missing_turnaround.png"
        self.assertTrue(any("cannot read runtime PNG" in x for x in validator.validate_directional_files(self.docs["art"]["assets"], ROOT)))
        asset["directional_body_path"] = "res://assets/../../project.godot"
        self.assertTrue(any("remain inside assets" in x for x in validator.validate_directional_files(self.docs["art"]["assets"], ROOT)))

    def test_directional_runtime_dimensions_and_hash_are_checked_from_png_bytes(self):
        asset = self.docs["art"]["assets"]["player_r17"]
        asset["directional_dimensions"] = [1, 1]
        asset["directional_source_sha256"] = "0" * 64
        errors = validator.validate_directional_files(self.docs["art"]["assets"], ROOT)
        self.assertTrue(any("PNG dimensions disagree" in x for x in errors))
        self.assertTrue(any("PNG bytes disagree" in x for x in errors))


if __name__ == "__main__":
    unittest.main()
