import { useEffect, useState } from 'react';
import { Button, Card, Empty, List, Space, Tag, Typography } from 'antd';
import { PlusOutlined } from '@ant-design/icons';
import { apiClient } from '../api/client';
import { useKBStore } from '../stores/kbStore';

const { Title, Text } = Typography;

interface KBRow {
  id: string;
  name: string;
  description: string;
  document_count: number;
  index_status: string;
  created_at: string;
}

const statusColors: Record<string, string> = {
  indexed: 'green',
  indexing: 'purple',
  failed: 'red',
  pending: 'default',
};

export default function KnowledgeBase(): JSX.Element {
  const { knowledgeBases, setKnowledgeBases, loading, setLoading } = useKBStore();

  useEffect(() => {
    async function fetchKBs() {
      setLoading(true);
      try {
        const data = await apiClient.get('knowledge-bases').json<KBRow[]>();
        setKnowledgeBases(data);
      } catch {
        setKnowledgeBases([]);
      } finally {
        setLoading(false);
      }
    }
    fetchKBs();
  }, [setKnowledgeBases, setLoading]);

  return (
    <>
      <section className="page-heading">
        <Title level={2}>知识库</Title>
        <Text type="secondary">管理 RAG 知识库和文档索引</Text>
      </section>
      <Space direction="vertical" size="middle" style={{ width: '100%' }}>
        <Button type="primary" icon={<PlusOutlined />}>
          新建知识库
        </Button>
        <List
          grid={{ gutter: 16, column: 3 }}
          loading={loading}
          dataSource={knowledgeBases}
          locale={{ emptyText: <Empty description="暂无知识库" /> }}
          renderItem={(item) => (
            <List.Item>
              <Card title={item.name}>
                <Space direction="vertical">
                  <Text type="secondary">{item.description || '无描述'}</Text>
                  <Space>
                    <Text>文档: {item.document_count}</Text>
                    <Tag color={statusColors[item.index_status] || 'default'}>
                      {item.index_status}
                    </Tag>
                  </Space>
                </Space>
              </Card>
            </List.Item>
          )}
        />
      </Space>
    </>
  );
}
