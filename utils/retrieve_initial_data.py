import sys
import json
from os.path import join
sys.path.append('.')
from hnfc_data_mgmt.sql_mgmt import get_connection, select_fields_where
from pipeline.config import DATA_PATH, SELECTED_NEWS_ITEMS_FILE_NAME, ALL_NEWS_ITEMS_FILE_NAME

ITEMS_USED_IN_PROMPTS = [291, 2036]
# ITEMS_USED_IN_PROMPTS = []

if __name__ == '__main__':

    # connection = get_connection()
    connection = get_connection(db_host="192.168.251.27",db_name="site1")

    review_level = 9
    item_fields = "id, title, url, url_2, review_url, item_class_4, text, claim, reasoning_text"
    sentence_fields = "new_sentence_id, sentence, big_predicate, sentence_class"

    item_list = []

    items = select_fields_where(connection, "annotate_item", item_fields, f"skip_validations = false AND review_level = {review_level} AND selected = true ORDER BY id")
    for item in items:
        if item[0] not in ITEMS_USED_IN_PROMPTS:
            item_dict = {}
            item_dict["item_id"] = item[0]
            item_dict["title"] = item[1]
            item_dict["url"] = item[2]
            item_dict["url_2"] = item[3]
            item_dict["review_url"] = item[4]
            item_dict["item_class"] = item[5]
            item_dict["text"] = item[6]
            item_dict["claim"] = item[7]
            item_dict["original_reasoning_text"] = item[8]

            sentence_list = []

            sentences = select_fields_where(connection, "annotate_sentence", sentence_fields, f"item_id = {item_dict['item_id']} AND check_worthy = 'FR'")
            for sentence in sentences:
                sentence_dict = {}
                sentence_dict["sentence_id"] = sentence[0]
                sentence_dict["sentence_text"] = sentence[1]
                sentence_dict["predicate"] = sentence[2]
                sentence_dict["sentence_class"] = sentence[3]
                sentence_list.append(sentence_dict)

            item_dict["fr_sentences"] = sentence_list

            item_list.append(item_dict)

    with open(join(DATA_PATH, SELECTED_NEWS_ITEMS_FILE_NAME), "w", encoding="utf-8") as write_file:
        json.dump(item_list, write_file, indent=4, separators=(",", ": "))

    print(f"{len(item_list)} selected news items recovered.")

    item_list = []

    items = select_fields_where(connection, "annotate_item", item_fields, f"skip_validations = false AND review_level = {review_level}")
    for item in items:
        if item[0] not in ITEMS_USED_IN_PROMPTS:
            item_dict = {}
            item_dict["item_id"] = item[0]
            item_dict["title"] = item[1]
            item_dict["url"] = item[2]
            item_dict["url_2"] = item[3]
            item_dict["review_url"] = item[4]
            item_dict["item_class"] = item[5]
            item_dict["text"] = item[6]
            item_list.append(item_dict)

    with open(join(DATA_PATH, ALL_NEWS_ITEMS_FILE_NAME), "w", encoding="utf-8") as write_file:
        json.dump(item_list, write_file, indent=4, separators=(",", ": "))

    print(f"{len(item_list)} news items recovered for checking url credibility.")

