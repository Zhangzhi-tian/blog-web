# 博客系统核心功能测试脚本
# 用于验证博客文章的创建、查询、删除功能是否正常

def create_blog(title, content):
    """模拟创建博客文章"""
    blog = {
        "title": title,
        "content": content,
        "status": "published"  # 文章状态：已发布
    }
    print(f"✅ 成功创建博客：《{title}》")
    return blog

def get_blog(blog_list, title):
    """模拟查询博客文章"""
    for blog in blog_list:
        if blog["title"] == title:
            print(f"✅ 找到博客：《{blog['title']}》，内容：{blog['content']}")
            return blog
    print(f"❌ 未找到标题为《{title}》的博客")
    return None

def delete_blog(blog_list, title):
    """模拟删除博客文章"""
    for i, blog in enumerate(blog_list):
        if blog["title"] == title:
            del blog_list[i]
            print(f"✅ 成功删除博客：《{title}》")
            return True
    print(f"❌ 删除失败：未找到标题为《{title}》的博客")
    return False

# 测试执行（模拟用户操作流程）
if __name__ == "__main__":
    print("="*50)
    print("         博客系统功能测试开始         ")
    print("="*50)
    
    # 初始化博客列表
    blog_list = []
    
    # 测试1：创建博客
    blog1 = create_blog("Git分支管理教程", "在GitHub中使用test分支管理测试代码")
    blog2 = create_blog("博客系统设计思路", "采用HTML+Python实现前后端基础功能")
    blog_list.extend([blog1, blog2])
    
    # 测试2：查询博客
    get_blog(blog_list, "Git分支管理教程")
    
    # 测试3：删除博客
    delete_blog(blog_list, "博客系统设计思路")
    
    # 测试4：查询已删除的博客（验证删除效果）
    get_blog(blog_list, "博客系统设计思路")
    
    print("="*50)
    print("         博客系统功能测试结束         ")
    print("="*50)