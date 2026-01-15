import React, { useCallback, useState } from 'react';
import { usePlaidLink } from 'react-plaid-link';
import { api } from '../services/api';

interface PlaidLinkProps {
  onSuccess: () => void;
}

export const PlaidLink: React.FC<PlaidLinkProps> = ({ onSuccess }) => {
  const [linkToken, setLinkToken] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const onSuccessCallback = useCallback(async (publicToken: string, metadata: any) => {
    setLoading(true);
    try {
      await api.exchangePublicToken(publicToken, metadata.institution?.name);
      await api.categorizeTransactions();
      onSuccess();
    } catch (error) {
      console.error('Failed to exchange token:', error);
      alert('Failed to connect bank account');
    } finally {
      setLoading(false);
    }
  }, [onSuccess]);

  const { open, ready } = usePlaidLink({
    token: linkToken,
    onSuccess: onSuccessCallback,
  });

  const handleClick = async () => {
    if (!linkToken) {
      setLoading(true);
      try {
        const response = await api.createLinkToken();
        setLinkToken(response.link_token);
        // Wait a moment for Plaid Link to initialize
        setTimeout(() => {
          setLoading(false);
        }, 500);
      } catch (error) {
        console.error('Failed to create link token:', error);
        alert('Failed to initialize Plaid Link');
        setLoading(false);
      }
    } else {
      open();
    }
  };

  return (
    <button
      onClick={handleClick}
      disabled={loading || (!ready && linkToken !== null)}
      className="bg-primary-600 text-white px-6 py-3 rounded-lg hover:bg-primary-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
    >
      {loading ? 'Loading...' : 'Connect Bank Account'}
    </button>
  );
};
