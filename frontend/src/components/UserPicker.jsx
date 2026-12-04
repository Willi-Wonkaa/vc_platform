import React from 'react';

export function UserPicker({ placeholder, fieldName = 'user', emptyText = 'Не выбран', multiple = false,
  preselect, filter, linkable = false, children }) {
  return <div className="category-chips" data-chip-select="" data-chip-single={multiple ? undefined : ''}
    data-select-remote="users" data-field-name={fieldName} data-empty-text={emptyText}
    data-linkable={linkable ? '' : undefined} data-preselect={preselect} data-filter={filter}>
    <div className="cat-chips-search"><input type="text" placeholder={placeholder} data-chips-search="" readOnly /></div>
    <div className="cat-chips-row" data-chips-selected="" />
    {children}
  </div>;
}
