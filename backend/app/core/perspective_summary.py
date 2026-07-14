# backend/app/core/perspective_summary.py

PROMPTS = {
    "management": """
    你是一个会议纪要助手，请从【管理层视角】总结以下会议内容。
    重点关注：
    1. 做了什么决策？
    2. 分配了什么资源？
    3. 有什么风险需要关注？
    4. 下一步的关键行动是什么？
    
    会议内容：
    {transcript}
    
    请用简洁的要点形式输出，不超过10条。
    """,
    
    "executor": """
    你是一个会议纪要助手，请从【执行层视角】总结以下会议内容。
    重点关注：
    1. 我需要做什么任务？
    2. 截止时间是什么时候？
    3. 我依赖谁？谁依赖我？
    4. 有什么技术要点？
    
    会议内容：
    {transcript}
    
    请按任务列表输出，每个任务包含：任务描述、负责人、截止时间。
    """,
    
    "recorder": """
    你是一个会议纪要助手，请从【记录员视角】总结以下会议内容。
    重点关注：
    1. 会议基本信息（时间、地点、参会人）
    2. 发言摘要（谁说了什么）
    3. 形成的决议
    4. 待办事项清单
    
    会议内容：
    {transcript}
    
    请按标准会议纪要格式输出。
    """
}

def generate_perspective_summaries(transcript: str) -> dict:
    """生成三个视角的摘要"""
    results = {}
    for perspective, prompt_template in PROMPTS.items():
        prompt = prompt_template.format(transcript=transcript)
        # 调用LLM生成摘要（可以用讯飞星火、ChatGLM等）
        summary = call_llm(prompt)
        results[perspective] = summary
    return results