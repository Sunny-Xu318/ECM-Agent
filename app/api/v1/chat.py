# app/api/v1/chat.py
import json
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from app.core.security import get_current_user_id
from app.api.v1.schemas import ChatRequest
from langchain_core.runnables import RunnableConfig 

#创建一个 FastAPI 路由器对象
router = APIRouter()
#处理 POST /chat 请求
@router.post("/chat")
async def chat(
    request: ChatRequest,
    current_user_id: int = Depends(get_current_user_id) #这个参数不是前端直接传的，而是通过 FastAPI 的依赖注入机制自动获取
):
    """
    聊天接口：支持订单查询和政策咨询
    
    - ORDER:  查询用户自己的订单
    - POLICY: 从知识库检索政策信息
    """
    # 在函数内部导入，避免模块加载顺序问题
    from app.graph.workflow import app_graph
    
    if app_graph is None: #如果 app_graph 还没准备好，就直接返回 503 错误
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Chat service is not fully initialized. Please try again in a moment."
        )

    async def event_generator():
        """SSE 流式响应生成器"""
        from app.graph.workflow import app_graph
        
        thread_id = f"{current_user_id}_{request.thread_id}" 
        #构造了工作流运行配置
        config: RunnableConfig = {"configurable": {"thread_id":  thread_id}}

        initial_state = {
            "question":  request.question,
            "user_id": current_user_id,
            "history": [], 
            "context": [],
            "order_data": None,
            "answer": ""
        }

        try:
            async for event in app_graph.astream_events( #让 app_graph 从 initial_state 开始运行，并以事件流的形式不断产出执行过程中的事件。
                initial_state, config, version="v2"
            ):
                kind = event["event"] #每个事件都是一个字典，其中 "event" 字段表示事件类型
                
                # 只处理 LLM 流式输出 ，模型流式吐 token 的事件
                if kind == "on_chat_model_stream":
                    data = event.get("data")
                    if data and isinstance(data, dict):
                        chunk = data.get("chunk")
                        if chunk:
                            content = chunk.content
                            if content:
                                payload = json.dumps({"token": content}, ensure_ascii=False)
                                yield f"data: {payload}\n\n"#SSE（Server-Sent Events）协议

            yield "data: [DONE]\n\n"
            
        except Exception as e: 
            error_msg = json.dumps({'error': str(e)}, ensure_ascii=False)
            yield f"data: {error_msg}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")