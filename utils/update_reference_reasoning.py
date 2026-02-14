import logging
import sys
import torch
import gc
import time
import json
from datetime import datetime
from os import makedirs
from os.path import join, exists
sys.path.append('.')
from llm_mgmt.pipeline_mgmt import get_gpu_pipeline, query_model
from pipeline.config import ROOT_LOGGER_ID, DATA_PATH, NEWS_ITEMS_FILE_NAME, EVALUATED_NEWS_ITEMS_FILE_NAME
from pipeline.config import RESULTS_FILE_NAME, RESULTS_PATH
from prompt_library.utils.a1_summarize_news_item_review import PROMPT as SUMMARIZE_NEWS_ITEM_REVIEW_PROMPT
from prompt_library.utils.a1_summarize_news_item_review import QUERY_TEXT as SUMMARIZE_NEWS_ITEM_REVIEW_QUERY_TEXT
from llm_mgmt.llm_ollama_mgmt import O_GEMMA_MODEL_NAME, O_GEMMA_LABEL
from llm_mgmt.llm_ollama_mgmt import O_DEEPSEEK_R1_MODEL_NAME, O_DEEPSEEK_R1_LABEL
from llm_mgmt.llm_ollama_mgmt import O_GEMMA3_27B_MODEL_NAME, O_GEMMA3_27B_LABEL
from llm_mgmt.llm_ollama_mgmt import O_DEEPSEEK_R1_32B_MODEL_NAME, O_DEEPSEEK_R1_32B_LABEL
from llm_mgmt.llm_deepseek_r1_mgmt import DEEPSEEK_R1_MODEL_NAME, DEEPSEEK_R1_LABEL
from pipeline.openai_loop import GPT_MODEL_LABEL
from hnfc_data_mgmt.sql_mgmt import get_connection, select_fields_where
from pipeline.json_helpers import extract_json

LOGGING_LEVEL = logging.INFO
logging.basicConfig(format='%(levelname)s : %(message)s', level=LOGGING_LEVEL)
logger = logging.getLogger(ROOT_LOGGER_ID)
logger.setLevel(LOGGING_LEVEL)


def summarize_reviews_update_initial_dataset(model_name):

    initial_data_file = join(DATA_PATH, NEWS_ITEMS_FILE_NAME)
    makedirs(RESULTS_PATH, exist_ok = True)
    evaluated_data_file = join(RESULTS_PATH, NEWS_ITEMS_FILE_NAME)

    logging.info("Loading data from %s ...", initial_data_file)

    with open(initial_data_file, encoding="utf-8") as json_file:
        items = json.load(json_file)

    connection = get_connection(db_host="192.168.251.27",db_name="site1")

    pipeline = None
    gc.collect()
    with torch.no_grad():
        torch.cuda.empty_cache()

    pipeline, _ = get_gpu_pipeline(model_name=model_name)

    item_no = 0
    for item in items:

        item_no += 1
        logging.info("Item %s of %s", item_no, len(items))
               
        try:
            item_id = item["item_id"]

            if item["item_id"] in [361, 191, 215, 132, 616, 618, 1129, 456, 579, 1011, 1110, 1120, 2123, 2278, 14188, 292, 34991, 300, 1113, 188, 171, 530, 1134, 2164, 2118, 2188, 1810, 2323, 14225, 14217, 36585, 1074, 509, 349, 2176, 1014, 1072, 2288, 36592, 193, 14224, 291, 2153, 1127, 365, 341, 1076, 500, 2238, 2163, 2240, 14194, 2137, 34987, 2129, 36840 ]:

                logging.info("Extracting review summary from item %s with model '%s'...", item["item_id"], model_name)

                items2 = select_fields_where(connection, "annotate_item", "claim,item_class_4,review_summary", f"id = {item_id}")                
                claim = items2[0][0]
                item_class_4 = items2[0][1]
                review_summary = items2[0][2]
                
                if item_class_4 == "T":
                    veracity = "True"
                if item_class_4 == "F":
                    veracity = "False"
                if item_class_4 == "PF":
                    veracity = "Partially False"
                if item_class_4 == "NA":
                    veracity = "Not Applicable"

                prompt = SUMMARIZE_NEWS_ITEM_REVIEW_PROMPT
                query_text = SUMMARIZE_NEWS_ITEM_REVIEW_QUERY_TEXT % (claim, veracity, review_summary)
               
                _, response_text = query_model(prompt, query_text, pipeline, model_name=model_name)
                logging.debug("Summarize review response: %s", response_text)

                response_json = extract_json(response_text)

                response_json = response_json[-1]
                logging.debug("Summarize review json: %s", response_json)

                extracted_summary = response_json["extracted_summary"]

                item["original_reasoning_text"] = extracted_summary

            with open(evaluated_data_file, "w", encoding="utf-8") as write_file:
                json.dump(items, write_file, indent=4, separators=(",", ": "))

        except TypeError:
            logging.info("Error summarizing review (TypeError)...")
            continue
        except KeyError:
            logging.info("Error summarizing review (KeyError)...")
            continue


def get_reviews_dict():

    initial_data_file = join(DATA_PATH, NEWS_ITEMS_FILE_NAME)

    with open(initial_data_file, encoding="utf-8") as json_file:
        items = json.load(json_file)

    reviews_dict = {}
    item_no = 0
    for item in items:

        item_no += 1
        logging.info("Item %s of %s", item_no, len(items))
               
        item_id = item["item_id"]

        if item["item_id"] in [361, 191, 215, 132, 616, 618, 1129, 456, 579, 1011, 1110, 1120, 2123, 2278, 14188, 292, 34991, 300, 1113, 188, 171, 530, 1134, 2164, 2118, 2188, 1810, 2323, 14225, 14217, 36585, 1074, 509, 349, 2176, 1014, 1072, 2288, 36592, 193, 14224, 291, 2153, 1127, 365, 341, 1076, 500, 2238, 2163, 2240, 14194, 2137, 34987, 2129, 36840 ]:
            reviews_dict[item["item_id"]] = item["original_reasoning_text"]
    
    return reviews_dict


def update_evaluated_data_file(reviews_dict, evaluated_model_label):

    evaluated_data_file = join(RESULTS_PATH, EVALUATED_NEWS_ITEMS_FILE_NAME % evaluated_model_label)

    with open(evaluated_data_file, encoding="utf-8") as json_file:
        items = json.load(json_file)

    item_no = 0
    for item in items:

        item_no += 1
        logging.info("Item %s of %s", item_no, len(items))
               
        item_id = item["item_id"]

        if item["item_id"] in [361, 191, 215, 132, 616, 618, 1129, 456, 579, 1011, 1110, 1120, 2123, 2278, 14188, 292, 34991, 300, 1113, 188, 171, 530, 1134, 2164, 2118, 2188, 1810, 2323, 14225, 14217, 36585, 1074, 509, 349, 2176, 1014, 1072, 2288, 36592, 193, 14224, 291, 2153, 1127, 365, 341, 1076, 500, 2238, 2163, 2240, 14194, 2137, 34987, 2129, 36840 ]:
            
            item["original_reasoning_text"] = reviews_dict[item["item_id"]]

            with open(evaluated_data_file, "w", encoding="utf-8") as write_file:
                json.dump(items, write_file, indent=4, separators=(",", ": "))


def update_results_data_file(reviews_dict, evaluated_model_label, evaluator_model_label):

    results_file = join(RESULTS_PATH, RESULTS_FILE_NAME % (evaluated_model_label, evaluator_model_label))

    with open(results_file, encoding="utf-8") as json_file:
        items = json.load(json_file)

    item_no = 0
    for item in items:

        item_no += 1
        logging.info("Item %s of %s", item_no, len(items))
               
        item_id = item["item_id"]

        if item["item_id"] in [361, 191, 215, 132, 616, 618, 1129, 456, 579, 1011, 1110, 1120, 2123, 2278, 14188, 292, 34991, 300, 1113, 188, 171, 530, 1134, 2164, 2118, 2188, 1810, 2323, 14225, 14217, 36585, 1074, 509, 349, 2176, 1014, 1072, 2288, 36592, 193, 14224, 291, 2153, 1127, 365, 341, 1076, 500, 2238, 2163, 2240, 14194, 2137, 34987, 2129, 36840 ]:
            
            item["original_reasoning_text"] = reviews_dict[item["item_id"]]

            with open(results_file, "w", encoding="utf-8") as write_file:
                json.dump(items, write_file, indent=4, separators=(",", ": "))



if __name__ == '__main__':

    logging.info("Launching main loop...")

    starting_time = datetime.now()

    # summarize_reviews_update_initial_dataset(O_GEMMA3_27B_MODEL_NAME)

    reviews_dict = get_reviews_dict()

    # update_evaluated_data_file(reviews_dict, O_GEMMA_LABEL)
    # update_evaluated_data_file(reviews_dict, O_DEEPSEEK_R1_LABEL)
    # update_evaluated_data_file(reviews_dict, DEEPSEEK_R1_LABEL)
    # update_evaluated_data_file(reviews_dict, GPT_MODEL_LABEL)

    update_results_data_file(reviews_dict, O_GEMMA_LABEL, O_DEEPSEEK_R1_32B_LABEL)
    update_results_data_file(reviews_dict, O_DEEPSEEK_R1_LABEL, O_DEEPSEEK_R1_32B_LABEL)
    update_results_data_file(reviews_dict, DEEPSEEK_R1_LABEL, O_DEEPSEEK_R1_32B_LABEL)
    update_results_data_file(reviews_dict, GPT_MODEL_LABEL, O_DEEPSEEK_R1_32B_LABEL)
    update_results_data_file(reviews_dict, O_GEMMA_LABEL, O_GEMMA3_27B_LABEL)
    update_results_data_file(reviews_dict, O_DEEPSEEK_R1_LABEL, O_GEMMA3_27B_LABEL)
    update_results_data_file(reviews_dict, DEEPSEEK_R1_LABEL, O_GEMMA3_27B_LABEL)
    update_results_data_file(reviews_dict, GPT_MODEL_LABEL, O_GEMMA3_27B_LABEL)

    ending_time = datetime.now()

    logging.info("Total time: %s.", ending_time - starting_time)
