from typing import List, Dict

class ImageQAService:
    def __init__(self, client):
        self.client = client

    async def ask(self, imgs_list: List[Dict], question: str) -> str:
        """
        处理图片列表的问答逻辑
        imgs_list: image_iter函数返回的图片数据列表
        question: 用户问题
        """
        if not imgs_list:
            return "没有提供图片内容。"
            
        # 过滤成功的图片
        successful_images = [img for img in imgs_list if img.get("status") == "success"]
        if not successful_images:
            return "所有图片处理失败，无法进行分析。"
        
        all_summaries = []
        current_batch_answers = []
        processed_count = 0
        
        # 按每两张图片分组处理
        for i in range(0, len(successful_images), 2):
            # 获取当前批次图片（1张或2张）
            batch_images = successful_images[i:i+2]
            
            # 处理当前批次
            answer = await self._ask_with_images(batch_images, question)
            if answer:  # 只记录有相关信息的答案
                current_batch_answers.append(answer)
                
            processed_count += len(batch_images)
            
            # 每处理50张图片进行一次总结
            if processed_count >= 50 or i + 2 >= len(successful_images):
                if current_batch_answers:
                    batch_summary = await self._summarize_batch(current_batch_answers, question)
                    if batch_summary:
                        all_summaries.append(batch_summary)
                
                # 重置计数器和答案列表
                current_batch_answers = []
                processed_count = 0
        
        # 提取最终答案
        final_answer = await self._extract_final_answer(all_summaries, question)
        return final_answer

    async def _ask_with_images(self, image_batch: List[Dict], question: str) -> str:
        """处理一批图片的问答"""
        if not image_batch:
            return ""
            
        content = [
            {"type": "text", "text": f"请分析以下图片，然后回答问题：{question}\n\n请只根据图片内容回答，如果图片与问题无关，请回答'无相关信息'。"}
        ]
        
        for img_data in image_batch:
            if img_data["status"] == "success":
                content.append({
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{img_data['b64']}"
                    }
                })
        
        messages = [
            {"role": "system", "content": "你是一个专业的文档分析助手，能够准确理解图片内容并回答问题。"},
            {"role": "user", "content": content}
        ]
        
        try:
            response = await self.client.chat(messages)
            if "无相关信息" in response or not response.strip():
                return ""
            return response
        except Exception as e:
            print(f"图片批次处理失败: {e}")
            return ""

    async def _summarize_batch(self, answers: List[str], question: str) -> str:
        """总结一个批次的答案"""
        if not any(answers):  # 如果没有有效答案
            return ""
            
        valid_answers = [ans for ans in answers if ans]
        if not valid_answers:
            return ""
            
        summary_prompt = f"""
        基于以下对问题"{question}"的多个回答，请进行总结归纳：
        
        {chr(10).join([f"{i+1}. {answer}" for i, answer in enumerate(valid_answers)])}
        
        请提供一个简洁、准确的总结，整合所有相关信息。
        """
        
        messages = [
            {"role": "system", "content": "你是一个专业的总结助手，能够准确整合多个回答的信息。"},
            {"role": "user", "content": summary_prompt}
        ]
        
        try:
            return await self.client.chat(messages)
        except Exception as e:
            print(f"批次总结失败: {e}")
            return ""

    async def _extract_final_answer(self, summaries: List[str], question: str) -> str:
        """从所有总结中提取最终答案"""
        valid_summaries = [s for s in summaries if s]
        if not valid_summaries:
            return "根据提供的图片内容，无法找到与问题相关的信息。"
            
        if len(valid_summaries) == 1:
            return valid_summaries[0]
            
        final_prompt = f"""
        基于以下对问题"{question}"的多个总结，请提取最终的完整答案：
        
        {chr(10).join([f"总结{i+1}: {summary}" for i, summary in enumerate(valid_summaries)])}
        
        请综合所有总结信息，提供一个全面、准确的最终答案,谨记不要表明你是从多个答案提取的。
        """
        
        messages = [
            {"role": "system", "content": "你是一个专业的答案提取助手，能够综合多个总结得出最终答案。"},
            {"role": "user", "content": final_prompt}
        ]
        
        try:
            return await self.client.chat(messages)
        except Exception as e:
            # 如果最终提取失败，返回第一个有效总结
            return valid_summaries[0]
        