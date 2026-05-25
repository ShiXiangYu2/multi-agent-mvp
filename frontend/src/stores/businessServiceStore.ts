import { create } from 'zustand';
import { apiClient } from '../api/client';

/** 客户企业 */
export interface CustomerCompany {
  id: string;
  name: string;
  short_name: string | null;
  unified_social_credit_code: string;
  legal_representative: string | null;
  registered_address: string | null;
  industry: string | null;
  scale: string | null;
  business_status: string;
  tags: string[];
  notes: string | null;
  contacts: Contact[];
  created_at: string;
}

/** 联系人 */
export interface Contact {
  id: string;
  company_id: string;
  name: string;
  phone: string | null;
  email: string | null;
  role: string | null;
  is_primary: boolean;
}

/** 服务目录 */
export interface ServiceCatalog {
  id: string;
  service_type: string;
  name: string;
  description: string | null;
}

/** 服务工单（后端嵌套格式） */
export interface ServiceOrder {
  id: string;
  customer_company: {
    id: string;
    name: string;
    unified_social_credit_code: string | null;
    business_status: string;
  };
  service_catalog: {
    id: string;
    service_type: string;
    name: string;
  };
  title: string;
  status: string;
  priority: string;
  owner_user_id: string | null;
  due_at: string | null;
  notes: string | null;
  created_at: string;
}

/** 材料提交记录 */
export interface MaterialSubmission {
  id: string;
  order_id: string;
  material_name: string;
  status: string;
  ai_review_status: string;
  ai_review_result: string;
  human_review_status: string;
  uploaded_at: string;
}

interface BusinessServiceState {
  // Customer companies
  customers: CustomerCompany[];
  customersLoading: boolean;
  selectedCustomer: CustomerCompany | null;
  selectedCustomerContacts: Contact[];
  selectedCustomerOrders: ServiceOrder[];

  fetchCustomers: () => Promise<void>;
  fetchCustomerDetail: (id: string) => Promise<void>;

  // Service orders
  orders: ServiceOrder[];
  ordersLoading: boolean;
  fetchOrders: () => Promise<void>;
}

export const useBusinessServiceStore = create<BusinessServiceState>((set) => ({
  customers: [],
  customersLoading: false,
  selectedCustomer: null,
  selectedCustomerContacts: [],
  selectedCustomerOrders: [],

  fetchCustomers: async () => {
    set({ customersLoading: true });
    try {
      const data = await apiClient.get('customer-companies?page=1&page_size=50').json<CustomerCompany[]>();
      set({ customers: data, customersLoading: false });
    } catch {
      set({ customers: [], customersLoading: false });
    }
  },

  fetchCustomerDetail: async (id: string) => {
    try {
      const [company, orders] = await Promise.all([
        apiClient.get(`customer-companies/${id}`).json<CustomerCompany>(),
        apiClient.get(`service-orders?customer_company_id=${id}`).json<ServiceOrder[]>(),
      ]);
      set({
        selectedCustomer: company,
        selectedCustomerContacts: company.contacts ?? [],
        selectedCustomerOrders: orders,
      });
    } catch {
      set({
        selectedCustomer: null,
        selectedCustomerContacts: [],
        selectedCustomerOrders: [],
      });
    }
  },

  orders: [],
  ordersLoading: false,

  fetchOrders: async () => {
    set({ ordersLoading: true });
    try {
      const data = await apiClient.get('service-orders?page=1&page_size=50').json<ServiceOrder[]>();
      set({ orders: data, ordersLoading: false });
    } catch {
      set({ orders: [], ordersLoading: false });
    }
  },
}));
