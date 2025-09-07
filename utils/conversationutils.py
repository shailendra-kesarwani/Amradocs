
def openaiapi(openai, model, all_conversations_openai):
    response_obj = openai.ChatCompletion.create(model=model, messages= all_conversations_openai)
    return response_obj
