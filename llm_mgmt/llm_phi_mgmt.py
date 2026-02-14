import transformers
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
import warnings
warnings.filterwarnings('ignore', '.*Sparse CSR tensor support is in beta state.*')

PHI_LABEL = "phi3"

PHI_MODEL_NAME = "microsoft/Phi-3.5-mini-instruct"

FULL_INSTRUCTION_PROMPT = """
<|system|>
%s<|end|>
<|user|>
%s<|end|>
<|assistant|>
"""


def get_gpu_pipeline(model_name=PHI_MODEL_NAME, device_map=None):

    tokenizer = AutoTokenizer.from_pretrained(model_name)

    quantization_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_use_double_quant=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.bfloat16
    )

    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        device_map=device_map,
        quantization_config=quantization_config,
   )
    
    
    pipeline = transformers.pipeline(
        "text-generation",
        model=model,
        tokenizer=tokenizer,
        device_map=device_map
    )

    return pipeline, tokenizer


def query_model(prompt, query_text, pipeline):

    query_text_with_prompt = build_instruction_query(prompt, query_text)

    results = []

    sequences = pipeline(
        query_text_with_prompt,
        max_new_tokens=1024,
        return_full_text=False,
        do_sample=False,
    )

    for sequence in sequences:
        results.append(sequence["generated_text"])

    response_text = sequences[0]['generated_text']

    return query_text_with_prompt, response_text


def build_instruction_query(prompt, query_text):
    query = FULL_INSTRUCTION_PROMPT % (prompt, query_text)
    return query
