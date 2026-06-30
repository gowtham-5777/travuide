interface ChatBubbleProps {
  from: 'user' | 'bot';
  text: string;
}

export default function ChatBubble({ from, text }: ChatBubbleProps) {
  const isUser = from === 'user';
  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>      
      <div
        className={`max-w-[70%] whitespace-pre-wrap p-3 rounded-lg mb-2 ${
          isUser ? 'bg-violet-600 text-white' : 'bg-gray-200 text-black'
        }`}
      >
        {text}
      </div>
    </div>
  );
}
